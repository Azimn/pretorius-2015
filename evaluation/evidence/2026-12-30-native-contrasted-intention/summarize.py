import json,sys,pathlib
root=pathlib.Path(sys.argv[1])
data={}
for f in sorted(root.glob("*.jsonl")):
 rows=[json.loads(x) for x in f.read_text().splitlines()]
 turns=[dict(step=r['step'],actor=r['actor'],line=r['reply'],intent=r['audit']['intent']) for r in rows if r.get('result')]
 verdicts=[r for r in rows if r.get('case_verdict')]
 if len(verdicts)!=1 or len(turns)!=6:
  print(f"INCOMPLETE {f}: {len(turns)}",file=sys.stderr);continue
 v=verdicts[0];data.setdefault(v['case'],{})[v['arm']]=dict(turns=turns,verdict=v)
metrics=dict(completed_cases=len(data),matched_cases=sum(len(x)==2 for x in data.values()),turns=sum(len(y['turns']) for x in data.values() for y in x.values()),baseline_passes=sum(x.get('baseline',{}).get('verdict',{}).get('pass_',False) for x in data.values()),candidate_passes=sum(x.get('candidate',{}).get('verdict',{}).get('pass_',False) for x in data.values()),unchanged=0,changed=0)
for x in data.values():
 if len(x)==2:
  for b,c in zip(x['baseline']['turns'],x['candidate']['turns']):
   metrics['unchanged' if b==c else 'changed']+=1
print(json.dumps(dict(metrics=metrics,cases=data),indent=2))
