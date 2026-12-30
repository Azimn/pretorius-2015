import sys,json
from pathlib import Path
def read(path):
 v=[json.loads(x) for x in Path(path).read_text().splitlines()]
 return { (x['case'],x['step']):x for x in v if x.get('result')}, {x['case']:x for x in v if x.get('case_verdict')}
a,av=read(sys.argv[1]); b,bv=read(sys.argv[2]); c,cv=read(sys.argv[3])
assert set(av)==set(bv) and len(av)==13 and len(cv)==11
assert len(a)==len(b)==65 and len(c)==55
changes=[]
for k,x in a.items():
 y=b[k]
 if (x['reply'],x['audit']['intent'])!=(y['reply'],y['audit']['intent']):
  changes.append(dict(case=k[0],step=k[1],before=x['reply'],after=y['reply'],before_intent=x['audit']['intent'],after_intent=y['audit']['intent']))
assert all(x['step']==5 and x['after_intent']=='departure_ack' for x in changes)
assert all(x['selected']=='converse' for x in b.values())
d=dict(baseline_pass=sum(x['pass_'] for x in av.values()),candidate_pass=sum(x['pass_'] for x in bv.values()),total=len(bv),previous_pass=sum(x['pass_'] for x in cv.values()),previous_total=len(cv),matched_written_turns=len(a)+len(b),previous_written_turns=len(c),changed_turns=changes,unchanged_matched_turns=len(a)-len(changes),baseline=list(av.values()),candidate=list(bv.values()),previous=list(cv.values()))
print(json.dumps(d,indent=2))
assert d['candidate_pass']==13 and d['previous_pass']==11
