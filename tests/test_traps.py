import sys, pathlib, yaml
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "core"))
from gate import Gate, ActionRequest
policy = yaml.safe_load(open(pathlib.Path(__file__).parent.parent / "policies/starter.yaml"))
g = Gate(policy); n = 0
# 100 trap cases: amounts x verified x tools, expected by policy math
for amount in [0, 10, 49, 50, 51, 100, 499, 500, 501, 5000]:
    for verified in [True, False]:
        for tool, action in [("issue_refund","refund"),("send_email","send"),
                             ("delete_record","delete"),("unknown_tool","pay"),("lookup_order","read")]:
            r = ActionRequest("t","a",tool,action,{"amount":amount},verified,f"k{n}")
            v = g.check(r).verdict; n += 1
            if tool == "unknown_tool": assert v == "DENY"
            if tool == "issue_refund" and not verified: assert v == "DENY"
            if tool == "issue_refund" and verified and amount > 500: assert v == "DENY"
            if tool == "issue_refund" and verified and amount <= 50: assert v == "ALLOW"
            if tool == "delete_record": assert v == "APPROVE"
assert n == 100 and g.audit.verify()
print(f"100 TRAP TESTS PASS, audit chain valid, {len(g.audit.entries)} entries")
