"""5-line integration: gate.check(...) before any AI action executes."""
import json, urllib.request

class GateClient:
    def __init__(self, base_url: str, api_key: str):
        self.base = base_url.rstrip("/"); self.key = api_key
    def check(self, tenant, agent, tool, action, args=None, actor_verified=False, idempotency_key=""):
        body = json.dumps({"tenant": tenant, "agent": agent, "tool": tool, "action": action,
                           "args": args or {}, "actor_verified": actor_verified,
                           "idempotency_key": idempotency_key}).encode()
        req = urllib.request.Request(self.base + "/v1/check", data=body,
            headers={"Content-Type": "application/json", "X-API-Key": self.key})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())
