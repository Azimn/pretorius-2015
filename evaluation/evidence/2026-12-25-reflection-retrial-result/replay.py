import json, subprocess, sys, tempfile
from pathlib import Path
d=Path("evaluation/evidence/2026-12-25-reflection-retrial-result")
sandbox=tempfile.TemporaryDirectory(); tmp=Path(sandbox.name)
modes=["hybrid-integrated-reflection-retrial-offline","hybrid-integrated-reflection-retrial-result-offline"]
def rows(path):
    data=path.read_text() if path.exists() else "".join(x.read_text() for x in sorted(path.parent.glob(path.stem+"-*.jsonl")))
    r=[json.loads(l) for l in data.splitlines()]
    for x in r:
        x.pop("mode",None); x["trace"].pop("elapsed_ms",None)
    return r
total=0
for src in sorted(Path("evaluation/evidence").glob("*/[cp]*.json")):
    if src.parent==d or src.name not in ("cases.json","probes.json"): continue
    obj=json.loads(src.read_text())
    if not isinstance(obj,dict) or not all(isinstance(v,list) and all(isinstance(x,str) for x in v) for v in obj.values()):
        print("Non-CLI format, excluded:",src); continue
    p=[tmp/(src.parent.name+"-"+str(i)+".jsonl") for i in range(2)]
    for i in range(2):
        subprocess.run([sys.executable,"-m","evaluation.pach_visit","--mode",modes[i],"--cases",str(src),"--output",str(p[i])],check=True)
    a,b=map(rows,p); assert a==b,src
    assert all(x["trace"]["calls"]==0 for x in a)
    total+=len(a); print(src,len(a),"identical")
a,b=map(rows,[d/"before.jsonl",d/"after.jsonl"])
assert len(a)==len(b)==183
assert all(x["trace"]["calls"]==0 for x in a+b)
diff=[(x["visitor"],x["turn"],x["reply"],y["reply"],y["trace"]["route"]) for x,y in zip(a,b) if x!=y]
print("Historical CLI controls identical:",total)
print("New paired actual CLI:",len(a),"identical:",len(a)-len(diff))
for v in diff: print(v)
assert sum(v[-1]=="reflection_retrial_result" for v in diff)==15
assert all(v[-1] in ("reflection_retrial_result","repair") for v in diff)
