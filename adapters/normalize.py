"""Adapters: vendor payload -> normalized ActionRequest. Thin, no policy here."""
def from_intercom(payload: dict) -> dict:
    return {"tenant": payload.get("workspace_id", ""), "agent": "fin",
            "tool": payload.get("connector", ""), "action": payload.get("action", ""),
            "args": payload.get("args", {}), "actor_verified": bool(payload.get("customer_authenticated")),
            "idempotency_key": payload.get("idempotency_key", "")}
def from_crisp(payload: dict) -> dict:
    return {"tenant": payload.get("website_id", ""), "agent": "hugo",
            "tool": payload.get("tool", ""), "action": payload.get("action", ""),
            "args": payload.get("args", {}), "actor_verified": bool(payload.get("otp_verified")),
            "idempotency_key": payload.get("idempotency_key", "")}
def from_mcp(payload: dict) -> dict:
    return {"tenant": payload.get("tenant", ""), "agent": payload.get("client", "mcp"),
            "tool": payload.get("tool", ""), "action": payload.get("action", "write"),
            "args": payload.get("arguments", {}), "actor_verified": bool(payload.get("oauth_verified")),
            "idempotency_key": payload.get("idempotency_key", "")}
