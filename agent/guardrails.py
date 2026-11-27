import json

FIELDS = {"inventory": ("onHand", "reserved"), "policy": ("dailyDemand", "leadDays", "buffer", "pack"),
          "calculate": ("units",)}


def observation(name, raw, task, state):
    if name == "draft":
        expected = f"{task['site']}-{task['sku']}-{state['calculate']['units']}"
        if isinstance(raw, dict) and raw.get("id") == expected:
            return {"id": expected}
    else:
        keys = FIELDS[name]
        if (isinstance(raw, dict) and all(type(raw.get(k)) is int and raw[k] >= 0 for k in keys)
                and (name != "policy" or raw["pack"] > 0)):
            return {k: raw[k] for k in keys}
    raise ValueError("invalid_result")


def verified_final(text, task, state):
    if "calculate" not in state:
        return False
    units = state["calculate"]["units"]
    if units and task["action"] == "draft" and "draft" not in state:
        return False
    try:
        answer = json.loads(text)
    except (TypeError, ValueError):
        return False
    return (isinstance(answer, dict) and type(answer.get("units")) is int and
            answer == {"units": units, "draft": state.get("draft", {}).get("id")})
