"""gomostha Action Gate API — industry-standard surface.
Auth: X-API-Key (hashed compare). Fail-closed. Approval queue with expiry.
Executor token: single-use, 60s, bound to args hash.
"""
import os, sys, hashlib, secrets, time, pathlib, yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "core"))
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from gate import Gate, ActionRequest

ROOT = pathlib.Path(__file__).resolve().parents[2]
policy = yaml.safe_load(open(ROOT / "policies/starter.yaml"))
gate = Gate(policy)
API_KEY_HASH = hashlib.sha256(os.environ.get("GATE_API_KEY", "dev-key-change-me").encode()).hexdigest()
approvals = {}   # id -> {req, status, expires}
tokens = {}      # token -> {args_hash, expires, used}

app = FastAPI(title="gomostha Action Gate", version="0.1.0")

def auth(key: str | None):
    if not key or hashlib.sha256(key.encode()).hexdigest() != API_KEY_HASH:
        raise HTTPException(401, "invalid api key")

class CheckIn(BaseModel):
    tenant: str; agent: str; tool: str; action: str
    args: dict = Field(default_factory=dict)
    actor_verified: bool = False
    idempotency_key: str = ""

@app.get("/health")
def health(): return {"ok": True, "kill_switch": gate.kill_switch, "audit_entries": len(gate.audit.entries)}

@app.post("/demo/check")
def demo_check(body: dict):
    """Public demo: refund verdict only, no token, no real action."""
    amt=float(body.get("amount",0))
    req=ActionRequest("demo","demo-agent","issue_refund","refund",{"amount":amt},True,"")
    dec=gate.check(req)
    return {"verdict":dec.verdict,"tier":dec.tier,"reasons":dec.reasons,"demo":True}

@app.post("/v1/check")
def check(body: CheckIn, x_api_key: str | None = Header(None)):
    auth(x_api_key)
    req = ActionRequest(body.tenant, body.agent, body.tool, body.action,
                        body.args, body.actor_verified, body.idempotency_key)
    dec = gate.check(req)
    out = {"verdict": dec.verdict, "tier": dec.tier, "reasons": dec.reasons,
           "policy_version": dec.policy_version}
    if dec.verdict == "APPROVE":
        aid = secrets.token_urlsafe(12)
        approvals[aid] = {"req": body.model_dump(), "status": "pending", "expires": time.time() + 900}
        out["approval_id"] = aid; out["expires_in_seconds"] = 900
    if dec.verdict == "ALLOW":
        out["executor_token"] = _issue_token(body.args)
    return out

def _issue_token(args: dict) -> str:
    import json
    tok = secrets.token_urlsafe(24)
    tokens[tok] = {"args_hash": hashlib.sha256(json.dumps(args, sort_keys=True).encode()).hexdigest(),
                   "expires": time.time() + 60, "used": False}
    return tok

@app.post("/v1/approvals/{aid}/approve")
def approve(aid: str, x_api_key: str | None = Header(None)):
    auth(x_api_key); a = approvals.get(aid)
    if not a or a["status"] != "pending": raise HTTPException(404, "approval not pending")
    if time.time() > a["expires"]: a["status"] = "expired"; raise HTTPException(410, "approval expired")
    a["status"] = "approved"
    return {"status": "approved", "executor_token": _issue_token(a["req"]["args"])}

@app.post("/v1/approvals/{aid}/reject")
def reject(aid: str, x_api_key: str | None = Header(None)):
    auth(x_api_key); a = approvals.get(aid)
    if not a or a["status"] != "pending": raise HTTPException(404, "approval not pending")
    a["status"] = "rejected"; return {"status": "rejected"}

@app.post("/v1/execute-verify")
def execute_verify(body: dict, x_api_key: str | None = Header(None)):
    """Executor calls this before running downstream action. Single-use."""
    auth(x_api_key); t = tokens.get(body.get("executor_token", ""))
    if not t or t["used"] or time.time() > t["expires"]:
        raise HTTPException(403, "token invalid/used/expired")
    import json
    h = hashlib.sha256(json.dumps(body.get("args", {}), sort_keys=True).encode()).hexdigest()
    if h != t["args_hash"]: raise HTTPException(403, "args changed after approval")
    t["used"] = True; return {"ok": True}

@app.get("/v1/audit/export")
def audit_export(x_api_key: str | None = Header(None)):
    auth(x_api_key)
    return {"chain_valid": gate.audit.verify(), "entries": gate.audit.entries}

@app.post("/v1/kill-switch")
def kill(body: dict, x_api_key: str | None = Header(None)):
    auth(x_api_key); gate.kill_switch = bool(body.get("on", True))
    return {"kill_switch": gate.kill_switch}

from fastapi.responses import HTMLResponse
@app.get("/", response_class=HTMLResponse)
def console():
    return (ROOT / "apps/console/index.html").read_text()
