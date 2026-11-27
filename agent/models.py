import json
import os
import urllib.request
from urllib.parse import urlparse

from tools.registry import DESCRIPTIONS


def endpoint():
    base = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    if not os.getenv("OPENAI_API_KEY") and urlparse(base).hostname not in ("127.0.0.1", "localhost", "::1"):
        raise RuntimeError("Set OPENAI_API_KEY or use a local model endpoint")
    return base


def openai_model(messages, schemas, task, state):
    payload = {"model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"), "messages": messages,
               "tools": schemas, "parallel_tool_calls": False, "temperature": 0, "max_tokens": 256}
    headers = {"Content-Type": "application/json"}
    if os.getenv("OPENAI_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["OPENAI_API_KEY"]
    request = urllib.request.Request(endpoint() + "/chat/completions",
                                     data=json.dumps(payload).encode(), headers=headers)
    with urllib.request.urlopen(request, timeout=120) as response:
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
