"""Join explicit held-in diagnostic judgments to the actual reply receipts."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys

base=Path(sys.argv[1])
grades={
 ("release","individual"):{
     "full":{"faculty_visitor":[1,11],"showman":[10],"parish_visitor":[6,10],"visitor_with_objections":[8]},
     "partial":{}},
 ("release","film-opinions"):{
     "full":{"faculty_visitor":[1,2,3,4,5,6,7,8,9,11],"showman":list(range(1,11)),
             "parish_visitor":[1,2,3,5,6,8,9,10],"visitor_with_objections":list(range(1,10))},
     "partial":{}},
 ("release-live","individual"):{"full":{"selby":[8],"thorpe":[8]},"partial":{"thorpe":[1]}},
 ("release-live","film-opinions"):{"full":{"selby":[1,2,3,5,6,7,8],"thorpe":[1,2,3,5,6,7,8]},
                                   "partial":{"selby":[4],"thorpe":[4]}},
}
writer=csv.writer(sys.stdout,lineterminator="\n")
writer.writerow(("suite","build","visitor","turn","relevance","route","calls"))
for (suite,build),positions in grades.items():
    path=base/suite/f"fixed-hybrid-integrated-{build}-offline.jsonl"
    matched={(v,t):grade for k,grade in (("full",2),("partial",1))
             for v,turns in positions[k].items() for t in turns}
    seen=set()
    c=Counter()
    for row in map(json.loads,path.open()):
        ident=(row["visitor"],row["turn"])
        seen.add(ident)
        val=matched.get(ident,0)
        route=row["trace"]["route"]
        calls=row["trace"]["calls"]
        assert not calls
        assert not val or route!="repair",(suite,build,ident,row["reply"])
        c[val]+=1
        writer.writerow((suite,build,*ident,val,route,calls))
    assert set(matched)<=seen
    print(suite,build,dict(c),file=sys.stderr)
