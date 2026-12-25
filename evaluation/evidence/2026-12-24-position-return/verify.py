import json
from pathlib import Path
import subprocess
import sys
import tempfile
D = Path(__file__).parent
BASE = "hybrid-integrated-position-loss-offline"
NEW = "hybrid-integrated-position-return-offline"
def read(path):
    rows = [json.loads(l) for l in path.read_text().splitlines()]
    for row in rows:
        row.pop("mode")
        row["trace"].pop("elapsed_ms", None)
    return rows
a,b = [read(D / (n+".jsonl")) for n in ("before","after")]
assert len(a)==len(b)
new = [(x,y) for x,y in zip(a,b) if y["trace"]["route"]=="position_return"]
assert len(new)==5
assert all(x["trace"]["route"]=="repair" and not y["trace"]["cause_confirmed"] for x,y in new)
diff = [(x,y) for x,y in zip(a,b) if x!=y]
assert len(diff)==6
assert all(y["trace"]["route"]=="position_return" or (y["visitor"]=="repeat" and y["turn"]==6) for x,y in diff)
print(f"target turns per arm: {len(a)}; admitted: {len(new)}; other changed: {len(diff)-len(new)}; unchanged: {len(a)-len(diff)}")
total=0
with tempfile.TemporaryDirectory() as temp:
    for i,p in enumerate(sorted(D.parent.glob("*/cases.json"))+sorted(D.parent.glob("*/probes.json"))):
        if p.parent==D: continue
        data=json.loads(p.read_text())
        if not isinstance(data,dict) or not all(isinstance(v,list) and all(isinstance(s,str) for s in v) for v in data.values()):
            print("non-CLI fixture excluded:",p); continue
        outputs = [Path(temp)/f"{i}-{j}.jsonl" for j in range(2)]
        for mode,target in zip((BASE,NEW),outputs):
            subprocess.run([sys.executable,"evaluation/pach_visit.py","--mode",mode,"--cases",str(p),"--output",str(target)],check=True)
        x,y=map(read,outputs)
        assert x==y,p
        total+=len(x)
print(f"earlier control turns exactly unchanged: {total}")
