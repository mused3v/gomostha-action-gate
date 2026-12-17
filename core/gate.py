"""gomostha governance library — action gate core (Week 1).
Decision before execute: ALLOW / APPROVE / DENY. Deterministic rules only;
no LLM judge for money/delete. Audit log is hash-chained, append-only.
"""
import hashlib, json, time, re
from dataclasses import dataclass, field

TIERS = {"read": "T0", "write": "T1", "send": "T2", "refund": "T2",
         "pay": "T3", "delete": "T3", "permission": "T3"}

@dataclass
class ActionRequest:
    tenant: str; agent: str; tool: str; action: str
    args: dict = field(default_factory=dict)
    actor_verified: bool = False
    idempotency_key: str = ""

@dataclass
class Decision:
    verdict: str  # ALLOW | APPROVE | DENY
    tier: str; reasons: list; policy_version: str

class AuditLog:
    def __init__(self): self.entries = []; self.prev = "GENESIS"
    def append(self, req: ActionRequest, dec: Decision) -> dict:
        redacted = {k: ("[redacted]" if re.search(r"email|phone|card|password|token", k, re.I) else v)
                    for k, v in req.args.items()}
        entry = {"ts": int(time.time()), "tenant": req.tenant, "agent": req.agent,
                 "tool": req.tool, "action": req.action, "args_redacted": redacted,
                 "args_hash": hashlib.sha256(json.dumps(req.args, sort_keys=True).encode()).hexdigest(),
                 "verdict": dec.verdict, "tier": dec.tier, "reasons": dec.reasons,
                 "policy_version": dec.policy_version, "prev_hash": self.prev}
        entry["hash"] = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()
        self.prev = entry["hash"]; self.entries.append(entry); return entry
    def verify(self) -> bool:
        prev = "GENESIS"
        for e in self.entries:
            if e["prev_hash"] != prev: return False
            body = {k: v for k, v in e.items() if k != "hash"}
            if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != e["hash"]:
                return False
            prev = e["hash"]
        return True

class Gate:
    def __init__(self, policy: dict):
        self.policy = policy
        self.version = str(policy.get("version", "1"))
        self.audit = AuditLog(); self.seen = {}
        self.kill_switch = False

    def check(self, req: ActionRequest) -> Decision:
        tier = TIERS.get(req.action, "T3")  # unknown action = highest risk
        reasons = []
        if self.kill_switch:
            dec = Decision("DENY", tier, ["kill_switch_on"], self.version)
        elif req.idempotency_key and req.idempotency_key in self.seen:
            dec = Decision("DENY", tier, ["duplicate_idempotency_key"], self.version)
        else:
            dec = self._rules(req, tier, reasons)
        if req.idempotency_key: self.seen[req.idempotency_key] = dec.verdict
        self.audit.append(req, dec)  # decision recorded BEFORE any execution
        return dec

    def _rules(self, req, tier, reasons):
        tools = self.policy.get("tools", {})
        rule = tools.get(req.tool)
        if rule is None:
            return Decision("DENY", tier, ["tool_not_allowlisted"], self.version)
        if rule.get("require_verified") and not req.actor_verified:
            return Decision("DENY", tier, ["actor_not_verified"], self.version)
        amount = float(req.args.get("amount", 0) or 0)
        deny_over = rule.get("deny_over"); approve_over = rule.get("approve_over")
        if deny_over is not None and amount > float(deny_over):
            return Decision("DENY", tier, [f"amount>{deny_over}"], self.version)
        if tier == "T3" and not rule.get("allow_t3"):
            return Decision("APPROVE", tier, ["t3_requires_named_approver"], self.version)
        if approve_over is not None and amount > float(approve_over):
            return Decision("APPROVE", tier, [f"amount>{approve_over}"], self.version)
        if tier == "T2" and rule.get("approve_t2"):
            return Decision("APPROVE", tier, ["t2_requires_approval"], self.version)
        return Decision("ALLOW", tier, ["policy_allow"], self.version)
