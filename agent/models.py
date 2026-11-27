import json
import os
import urllib.request

from tools.registry import DESCRIPTIONS


def openai_model(messages, schemas, task, state):
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("Set OPENAI_API_KEY for live mode")
    payload = {"model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"), "messages": messages,
               "tools": schemas, "parallel_tool_calls": False}
    request = urllib.request.Request("https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode(), headers={"Authorization": "Bearer " + key,
        "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=45) as response:
        data = json.load(response)
    message = data["choices"][0]["message"]
    return {k: message[k] for k in ("role", "content", "tool_calls") if k in message}, data["usage"]


def replay(messages, schemas, task, state):
    order = ["inventory", "policy", "calculate"]
    if task["action"] == "draft" and state.get("calculate", {}).get("units", 0):
        order.append("draft")
    for name in order:
        if name not in state:
            args = {"site": task["site"], "sku": task["sku"], "purpose": DESCRIPTIONS[name]}
            return {"role": "assistant", "content": None, "tool_calls": [{
                "type": "function", "id": f"step-{len(messages)}",
                "function": {"name": name, "arguments": json.dumps(args)}}]}, {}
    answer = {"units": state["calculate"]["units"], "draft": state.get("draft", {}).get("id")}
    return {"role": "assistant", "content": json.dumps(answer)}, {}
