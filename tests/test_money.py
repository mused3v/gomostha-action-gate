import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "core"))
from money_rules import MoneyRules, replay
m = MoneyRules()
assert m.check("c1", 40)["verdict"] == "ALLOW"
assert m.check("c1", 120)["verdict"] == "APPROVE"
assert m.check("c1", 900)["verdict"] == "DENY"
assert m.check("c2", None, charge_amount=200)["verdict"] == "APPROVE"  # omission
assert "refund_larger_than_charge" in m.check("c3", 300, charge_amount=200)["reasons"]
m2 = MoneyRules(cumulative_cap_30d=100)
for _ in range(3): m2.check("c9", 40)
assert "cumulative" in str(m2.check("c9", 40)["reasons"])  # partials add up
s = MoneyRules(); s.shadow = True
out = s.check("c1", 900); assert out["verdict"] == "ALLOW" and out["shadow_verdict"] == "DENY"
rep = replay([{"customer":"a","amount":40},{"customer":"a","amount":120},{"customer":"b","amount":900}])
assert rep["would_escalate"] == 1 and rep["would_deny"] == 1 and rep["dollars_protected"] == 1020
print("MONEY RULES + SHADOW + REPLAY TESTS PASS", rep)
