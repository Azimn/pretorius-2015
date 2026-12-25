"""Call against an independent checkout; fixture is frozen in this directory."""
import importlib.util
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
spec=importlib.util.spec_from_file_location("fixture",Path(__file__).with_name("fixture.py"))
f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
out=[]
for name,prefix,turns,positive in f.cases():
    v=f.RecollectionVisit(f.Individual(),"Guest")
    rows=[f.record(v,s) for s in (*prefix,*turns)]
    a=rows[len(prefix):]
    card=f.CARD
    entry=a[0]["active"]=="painting" and a[0]["reply"] in card.opening
    full=entry and len(a)==4 and {a[1]["reply"],a[2]["reply"]}==set(card.detail) and a[3]["active"] is None and a[3]["reply"] not in card.detail+card.opening
    no_restart=all(r["reply"] not in (f.CLOCK,f.WHY) for r in a)
    no_leak=all(r["active"]!="painting" and r["reply"] not in card.detail+card.opening for r in a[(1 if positive else 0):])
    out.append(dict(case=name,positive=positive,entry=entry,full=full,no_restart=no_restart,no_leak=no_leak,rows=rows))
print(json.dumps(out,indent=2))
