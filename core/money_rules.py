"""Stateful money rules — the real product. Per-call cap is commodity;
state across calls is not. Tracks cumulative/velocity/omission/over-charge."""
import time
from collections import defaultdict

class MoneyRules:
    def __init__(self, cumulative_cap_30d=500, velocity_per_hour=10, approve_over=50, deny_over=500):
        self.cumulative_cap = cumulative_cap_30d
        self.velocity = velocity_per_hour
        self.approve_over = approve_over; self.deny_over = deny_over
        self.history = []  # (ts, customer, amount, agent)
        self.shadow = False

    def check(self, customer: str, amount, charge_amount=None, agent="fin", dispute_open=False) -> dict:
        now = time.time(); reasons = []
        if amount is None:
            reasons.append("refund_by_omission_full_refund")
            amount = charge_amount or self.deny_over + 1
        amount = float(amount)
        if dispute_open: reasons.append("dispute_open_freeze")
        if charge_amount is not None and amount > float(charge_amount):
            reasons.append("refund_larger_than_charge")
        recent = [h for h in self.history if h[1] == customer and now - h[0] < 30*86400]
        cumulative = sum(h[2] for h in recent) + amount
        if cumulative > self.cumulative_cap: reasons.append(f"cumulative_30d_{cumulative:.0f}_over_cap")
        hour = [h for h in self.history if h[3] == agent and now - h[0] < 3600]
        if len(hour) >= self.velocity: reasons.append("velocity_limit_agent_hour")
        if amount > self.deny_over: verdict = "DENY"
        elif reasons or amount > self.approve_over: verdict = "APPROVE"
        else: verdict = "ALLOW"
        if verdict == "ALLOW" or self.shadow:
            self.history.append((now, customer, amount, agent))
        return {"verdict": "ALLOW" if self.shadow else verdict,
                "shadow_verdict": verdict, "reasons": reasons, "amount": amount,
                "cumulative_30d": cumulative}

def replay(refunds: list, rules: MoneyRules | None = None) -> dict:
    """Retrospective replay: last-90-days refunds -> one-page dollar report."""
    rules = rules or MoneyRules(); escalated = denied = 0; dollars = 0.0
    for r in refunds:
        out = rules.check(r.get("customer",""), r.get("amount"), r.get("charge_amount"), r.get("agent","fin"))
        if out["shadow_verdict"] == "APPROVE": escalated += 1; dollars += out["amount"]
        if out["shadow_verdict"] == "DENY": denied += 1; dollars += out["amount"]
    return {"total_refunds": len(refunds), "would_escalate": escalated,
            "would_deny": denied, "dollars_protected": dollars}
