import json
import re
import sqlite3
from urllib.error import URLError

from agent.guardrails import observation, verified_final
from agent.planner import PROMPT
from tools.registry import execute, schemas


def run(task, model, store, approve=lambda *_: False, *, recover=True, cap=8, dispatch=execute):
    if (task["site"] not in ("east", "west") or task["action"] not in ("recommend", "draft")
            or not re.fullmatch(r"[A-Z][A-Z0-9-]{0,31}", task["sku"])):
        raise ValueError("Invalid site, SKU or action")
    messages = [{"role": "system", "content": PROMPT}, {"role": "user", "content": json.dumps(task)}]
    state, trace = {}, []
    usage = {"prompt_tokens": 0, "completion_tokens": 0}
    contracts = schemas(task)
    status = "step_limit"
    for step in range(1, cap + 1):
        event = {"step": step}
        trace.append(event)
        try:
            message, billed = model(messages, contracts, task, state)
            for key in usage:
                usage[key] += billed.get(key, 0)
            event["usage"] = {key: billed.get(key, 0) for key in usage}
            calls = message.get("tool_calls") or []
        except (URLError, TimeoutError, KeyError, IndexError, TypeError, ValueError, RuntimeError) as exc:
            event["error"] = str(exc)
            status = "provider_error"
            break
        messages.append(message)
        if not calls:
            event["final"] = message.get("content")
            if verified_final(event["final"], task, state):
                status = "complete"
                break
            event["error"] = "unverified_final"
            messages.append({"role": "user", "content": "Verify the quantity and draft against tool "
                             "observations. Finish missing steps and return the required JSON."})
            continue
        call = calls[0] if isinstance(calls, list) and len(calls) == 1 else None
        function = call.get("function") if isinstance(call, dict) else None
        if (not isinstance(function, dict) or not isinstance(function.get("name"), str)
                or not isinstance(function.get("arguments"), str)
                or not isinstance(call.get("id"), str) or not call["id"]):
            event.update(proposed_calls=calls, observation={"error": "malformed_tool_call"})
            # An incomplete call cannot participate in the provider's tool-response protocol.
            messages.pop()
            if not recover:
                status = "tool_error"
                break
            messages.append({"role": "user", "content": "No calls were executed. Send exactly one tool "
                             "call with its function name and JSON arguments. Wait for the result."})
            continue
        name = function["name"]
        event.update(tool=name, arguments=function["arguments"])
        try:
            args = json.loads(function["arguments"])
            raw = dispatch(name, args, task, state, store, approve)
            result = observation(name, raw, task, state)
            state[name] = result
        except json.JSONDecodeError:
            result = {"error": "invalid_json"}
        except ValueError as exc:
            result = {"error": str(exc)}
        except (OSError, sqlite3.Error):
            result = {"error": "tool_unavailable"}
        event["observation"] = result
        messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result)})
        if result.get("error") in ("unknown_item", "approval_denied"):
            status = result["error"]
            break
        if "error" in result and not recover:
            status = "tool_error"
            break
    return {"status": status, "units": state.get("calculate", {}).get("units"),
            "draft": state.get("draft", {}).get("id"), "trace": trace, "usage": usage}
