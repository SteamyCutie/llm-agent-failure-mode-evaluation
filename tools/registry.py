from . import implementations as impl

DESCRIPTIONS = {
    "inventory": "Read stock on hand and reservations for the requested item.",
    "policy": "Read demand, lead time, buffer and supplier pack size.",
    "calculate": "Compute whole-pack replenishment units using both previous reads.",
    "draft": "Save the verified positive quantity locally after operator confirmation.",
}


def schemas(task):
    properties = {k: {"type": "string", "enum": [task[k]]} for k in ("site", "sku")}
    properties["purpose"] = {"type": "string", "description": "Brief operational objective for this step."}
    return [{"type": "function", "function": {"name": name, "description": desc,
             "strict": True, "parameters": {"type": "object", "properties": properties,
             "additionalProperties": False, "required": list(properties)}}}
            for name, desc in DESCRIPTIONS.items()]


def execute(name, args, task, state, store, approve):
    if name not in DESCRIPTIONS:
        raise ValueError("unknown_tool")
    # Enforce the same required keys, types and scoped enums offered to the model.
    if (type(args) is not dict or set(args) != {"site", "sku", "purpose"}
            or not isinstance(args["purpose"], str)
            or any(args[k] != task[k] for k in ("site", "sku"))):
        raise ValueError("invalid_arguments")
    site, sku = task["site"], task["sku"]
    if name == "inventory":
        return impl.inventory(store, site, sku)
    if name == "policy":
        return impl.policy(store, site, sku)
    if not {"inventory", "policy"} <= state.keys():
        raise ValueError("missing_inputs")
    if name == "calculate":
        return impl.calculate(state)
    units = state.get("calculate", {}).get("units", 0)
    if task["action"] != "draft" or units <= 0:
        raise ValueError("draft_out_of_scope")
    if not approve(site, sku, units):
        raise ValueError("approval_denied")
    return impl.draft(store, site, sku, units)
