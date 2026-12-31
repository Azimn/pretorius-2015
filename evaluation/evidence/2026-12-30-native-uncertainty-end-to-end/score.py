import json,pathlib
root=pathlib.Path('.')
def rows(name):
 return [json.loads(l) for l in (root/(name+'.jsonl')).read_text().splitlines()]
def actual(name): return [r for r in rows(name) if r.get('result')]
def score():
 allpairs=[]
 expected=('Then let us leave it undecided.','personal_account_ack')
 for context in ('invite','repeat'):
  observed={(r['case'],r['arm']):r for r in actual(context+'-pass')}
  for x in json.loads((root/(context+'-accepted-fixture.json')).read_text()):
   old,new=(observed[x['id'],arm] for arm in ('baseline','candidate'))
   fields=lambda r:(r['reply'],r['audit']['intent'])
   b,c=fields(old),fields(new)
   allpairs.append(dict(context=context,case=x['id'],input=x['sixth'],target=x['target'],baseline=b,candidate=c,baseline_correct=(b==expected) if x['target'] else b!=expected,candidate_correct=(c==expected) if x['target'] else c==b,acknowledged=bool(new['ack']['acknowledged'])))
 return dict(pairs=len(allpairs),targets=sum(x['target'] for x in allpairs),baseline=sum(x['baseline_correct'] for x in allpairs),candidate=sum(x['candidate_correct'] for x in allpairs),controls_unchanged=sum(not x['target'] and x['baseline']==x['candidate'] for x in allpairs),raw=allpairs,follow_on=[dict(case=r['case'],reply=r['reply'],intent=r['audit']['intent']) for r in actual('after-candidate')])
if __name__=='__main__': print(json.dumps(score(),indent=2))
