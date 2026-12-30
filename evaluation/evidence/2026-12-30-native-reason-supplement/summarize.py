import json,pathlib,sys
root=pathlib.Path(sys.argv[1])
prior=pathlib.Path(sys.argv[2])
files=[*root.glob('defer-challenge-*.jsonl'),*root.glob('reason-*.jsonl'),*root.glob('guard-*.jsonl'),root/'target.jsonl',root/'target-on.jsonl']
def fields(r):
 i=r['intent'] or {}
 return (r['actor'],r['selected'],r['reply'],r['audit']['intent'],tuple((k,i.get(k)) for k in ('actor','tick','intent','status','source','content_sha256','question_spans','declaration_act','resolved_tick')))
def extract(files):
 allrows={};verdicts={}
 for f in files:
  if not f.exists():continue
  rows=[]
  for l in f.read_text().splitlines():
   try:r=json.loads(l)
   except ValueError:continue
   rows.append(r)
  complete={(r['arm'],r['case']) for r in rows if r.get('case_verdict')}
  for r in rows:
   if r.get('result') and (r['arm'],r['case']) in complete:
    key=r['arm'],r['case'],r['step']
    if key in allrows:assert fields(r)==fields(allrows[key]),key
    allrows[key]=r
   if r.get('case_verdict'):verdicts[r['arm'],r['case']]=r
 return allrows,verdicts
r,v=extract(files)
old,_=extract([prior])
# Prior compact export can contain verdicts; retain all historical rows from archived completed run.
for l in prior.read_text().splitlines():
 x=json.loads(l)
 if x.get('result') and x['arm']=='defer-challenge':old[x['arm'],x['case'],x['step']]=x
b={k[1:]:x for k,x in r.items() if k[0]=='defer-challenge'}
c={k[1:]:x for k,x in r.items() if k[0]=='reason'}
historical={k[1:]:x for k,x in old.items() if k[0]=='defer-challenge'}
for k in set(b)&set(historical):assert fields(b[k])==fields(historical[k]),k
baseline={**historical,**b}
paired=set(c)&set(baseline)
delta=[]
for k in sorted(paired):
 x,y=baseline[k],c[k]
 if fields(x)!=fields(y):
  delta.append(dict(case=k[0],step=k[1],before=x['reply'],after=y['reply'],before_intent=x['audit']['intent'],after_intent=y['audit']['intent']))
summary=dict(baseline_fresh_completed=len(b)//2,candidate_fresh_completed=len(c)//2,historical_baseline_completed=len(historical)//2,
 fresh_baseline_historical_identical=len(set(b)&set(historical)),paired_lines=len(paired),matched_fresh_lines=len(set(b)&set(c)),changed_lines=len(delta),unchanged_lines=len(paired)-len(delta),changes=delta,
 candidate_misses=[dict(case=k[1],expected=x['expected'],actual=x['actual']) for k,x in v.items() if k[0]=='reason' and not x['pass_']])
print(json.dumps(summary,indent=2))
with (root/'transcripts.jsonl').open('w') as f:
 for k in sorted(r):f.write(json.dumps(r[k])+'\n')
 for k in sorted(v):f.write(json.dumps(v[k])+'\n')
