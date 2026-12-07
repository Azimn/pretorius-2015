"""Join the nonblind 0/1/2 relevance judgments to matched conversations."""
import csv
import json
from collections import Counter
from pathlib import Path
import sys

p=Path(sys.argv[1])
scores={
 ("release","film-opinions"):({"returning_guest":[7]},{}),
 ("release","opinions500"):({"physician":[1,2,4,5,6,7],"printer":[1,2,3,4,5],
   "innkeeper":[1,2,3,4,6,7],"student":[1,2,3,5,6,8],"playgoer":[1,2,4,7],
   "returning_guest":[2,3,4,6,7]},{"physician":[3]}),
 ("release-live","film-opinions"):({"bonner":[8],"latham":[8]},{"latham":[1,7]}),
 ("release-live","opinions500"):({"bonner":[1,4,7,8],"latham":[1,2,4,5,8]},{"latham":[7]}),
}
w=csv.writer(sys.stdout,lineterminator="\n")
w.writerow(("suite","build","visitor","turn","grade","route","calls"))
for (suite,build),(full,partial) in scores.items():
    marks={(v,i):n for group,n in ((full,2),(partial,1)) for v,turns in group.items() for i in turns}
    counts=Counter()
    seen=set()
    for x in map(json.loads,(p/suite/f"fixed-hybrid-integrated-{build}-offline.jsonl").open()):
        k=(x["visitor"],x["turn"])
        seen.add(k)
        n=marks.get(k,0)
        t=x["trace"]
        assert t["calls"]==0
        assert not n or t["route"]!="repair", (k,x["reply"])
        w.writerow((suite,build,*k,n,t["route"],t["calls"]))
        counts[n]+=1
    assert set(marks)<=seen
    print(suite,build,dict(counts),file=sys.stderr)
