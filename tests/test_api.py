import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "apps/gate-api"))
from fastapi.testclient import TestClient
from main import app
c = TestClient(app); H = {"X-API-Key": "dev-key-change-me"}
assert c.get("/health").json()["ok"]
assert c.post("/v1/check", json={}).status_code in (401, 422)
r = c.post("/v1/check", headers=H, json={"tenant":"d","agent":"fin","tool":"issue_refund","action":"refund","args":{"amount":30},"actor_verified":True}).json()
assert r["verdict"] == "ALLOW" and r["executor_token"], r
v = c.post("/v1/execute-verify", headers=H, json={"executor_token": r["executor_token"], "args": {"amount": 30}})
assert v.status_code == 200
v2 = c.post("/v1/execute-verify", headers=H, json={"executor_token": r["executor_token"], "args": {"amount": 30}})
assert v2.status_code == 403  # single-use
r = c.post("/v1/check", headers=H, json={"tenant":"d","agent":"fin","tool":"issue_refund","action":"refund","args":{"amount":200},"actor_verified":True}).json()
assert r["verdict"] == "APPROVE" and r["approval_id"]
a = c.post(f"/v1/approvals/{r['approval_id']}/approve", headers=H).json()
assert a["status"] == "approved" and a["executor_token"]
r = c.post("/v1/check", headers=H, json={"tenant":"d","agent":"fin","tool":"issue_refund","action":"refund","args":{"amount":900},"actor_verified":True}).json()
assert r["verdict"] == "DENY"
e = c.get("/v1/audit/export", headers=H).json()
assert e["chain_valid"] and len(e["entries"]) >= 3
print("API TESTS PASS", len(e["entries"]), "audit entries, chain valid")
