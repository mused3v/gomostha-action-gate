import sys, pathlib, yaml
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "core"))
from gate import Gate, ActionRequest

policy = yaml.safe_load(open(pathlib.Path(__file__).parent.parent / "policies/starter.yaml"))
g = Gate(policy)
def req(tool, action, amount=0, verified=True, key=""):
    return ActionRequest("demo", "fin-support", tool, action, {"amount": amount, "email": "a@b.com"}, verified, key)

cases = [
    ("small refund auto", req("issue_refund", "refund", 30), "ALLOW"),
    ("mid refund approval", req("issue_refund", "refund", 200), "APPROVE"),
    ("big refund blocked", req("issue_refund", "refund", 600), "DENY"),
    ("unverified refund blocked", req("issue_refund", "refund", 10, verified=False), "DENY"),
    ("unknown tool blocked", req("stripe_direct", "pay", 10), "DENY"),
    ("delete needs approver", req("delete_record", "delete"), "APPROVE"),
    ("send email approval", req("send_email", "send"), "APPROVE"),
    ("lookup verified ok", req("lookup_order", "read"), "ALLOW"),
]
for name, r, want in cases:
    got = g.check(r).verdict
    print(f"{'PASS' if got==want else 'FAIL'} {name}: {got} (want {want})")
    assert got == want, name

# duplicate + kill switch + audit chain
assert g.check(req("issue_refund", "refund", 30, key="k1")).verdict == "ALLOW"
assert g.check(req("issue_refund", "refund", 30, key="k1")).verdict == "DENY"
g.kill_switch = True
assert g.check(req("lookup_order", "read")).verdict == "DENY"
assert g.audit.verify(), "audit chain broken"
assert "[redacted]" in str(g.audit.entries[0]["args_redacted"])
print(f"PASS duplicate/kill-switch/audit-chain/redaction ({len(g.audit.entries)} entries)")
print("ALL TESTS PASS")
