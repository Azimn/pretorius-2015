"""Compare actual CLI transcripts; run old CLI-compatible evidence cases."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
here = Path(__file__).resolve().parent
base = "hybrid-integrated-position-return-offline"
candidate = "hybrid-integrated-reflection-objection-offline"

def rows(path):
    result = [json.loads(line) for line in path.read_text().splitlines()]
    for row in result:
        row.pop("mode")
        row["trace"].pop("elapsed_ms", None)
        assert row["trace"]["calls"] == 0
    return result

a, b = rows(here/"before.jsonl"), rows(here/"after.jsonl")
assert len(a)==len(b)
fixed = [v for u,v in zip(a,b) if v["trace"]["route"]=="reflection_objection"]
assert len(fixed)==6
assert all(u["trace"]["route"]=="repair" for u,v in zip(a,b) if v["trace"]["route"]=="reflection_objection")
changed = [(u,v) for u,v in zip(a,b) if u!=v]
assert len(changed)==7 and changed[-1][1]["visitor"]=="repeat" and changed[-1][1]["turn"]==7
print(f"New fixture: {len(a)} actual turns/arm; {len(fixed)} targeted repairs, {len(a)-len(changed)} unchanged; one subsequent repair varied.")
n=0
with tempfile.TemporaryDirectory() as tmp:
    for p in sorted(here.parent.glob("*/**/*.json")):
        if p.parent == here or p.name not in ("cases.json","probes.json"): continue
        obj=json.loads(p.read_text())
        if not isinstance(obj,dict) or not all(isinstance(v,list) and all(isinstance(t,str) for t in v) for v in obj.values()):
            print("Non-CLI case format skipped:",p)
            continue
        outputs=[Path(tmp)/f"{i}.jsonl" for i in range(2)]
        for mode,out in zip((base,candidate),outputs):
            subprocess.run([sys.executable,"evaluation/pach_visit.py","--mode",mode,"--cases",str(p),"--output",str(out)],check=True)
        left,right=map(rows,outputs)
        assert left==right,p
        n+=len(left)
        for out in outputs: out.unlink()
print(f"Older CLI controls unchanged: {n} turns/arm.")
