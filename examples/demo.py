import sys, pathlib, yaml
sys.path.insert(0,str(pathlib.Path(__file__).parent.parent/"core"))
from gate import Gate, ActionRequest
g=Gate(yaml.safe_load(open(pathlib.Path(__file__).parent.parent/"policies/starter.yaml")))
for amt,key in [(40,"d1"),(120,"d2"),(900,"d3"),(40,"d1")]:
    r=g.check(ActionRequest("demo","fin","issue_refund","refund",{"amount":amt},True,key))
    print(f"${amt} refund -> {r.verdict} {r.reasons}")
print("audit chain valid:",g.audit.verify())
