"""Map hand judgments onto actual, model-free receipts. Write diagnostic scores."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys

root=Path(sys.argv[1])
scores=json.loads(Path(__file__).with_name("judgments.json").read_text())
paths={
 "observation_control":"final-development/fixed-hybrid-integrated-habits-offline.jsonl",
 "observation_final":"final-development/fixed-hybrid-integrated-individual-offline.jsonl",
 "knowledge_control":"release-knowledge-hybrid-integrated-habits-offline.jsonl",
 "knowledge_final":"final-knowledge-individual.jsonl",
 "boundary_control":"boundaries-hybrid-integrated-habits-offline.jsonl",
 "boundary_final":"final-boundaries-individual.jsonl",
 "coach_control":"release-coach-hybrid-integrated-habits-offline.jsonl",
 "coach_final":"final-coach-individual.jsonl"
}
w=csv.writer(sys.stdout,lineterminator="\n")
w.writerow(("arm","visitor","turn","relevance","route","calls"))
for arm, p in paths.items():
 row=scores[arm]
 labels={(v,t):n for k,n in (("full",2),("partial",1)) for v,turns in row[k].items() for t in turns}
 c=Counter()
 visited=set()
 for r in map(json.loads,(root/p).open()):
  key=(r["visitor"],r["turn"])
  val=labels.get(key,0)
  visited.add(key)
  assert r["trace"]["calls"]==0
  assert not val or r["trace"]["route"]!="repair",(arm,key,r)
  c[val]+=1
  c["repairs"]+=r["trace"]["route"]=="repair"
  w.writerow((arm,*key,val,r["trace"]["route"],r["trace"]["calls"]))
 assert set(labels)<=visited
 print(arm,dict(c),file=sys.stderr)
