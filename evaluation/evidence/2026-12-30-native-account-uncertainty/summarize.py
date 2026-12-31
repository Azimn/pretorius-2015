import json,sys,pathlib
out=pathlib.Path(sys.argv[1]); here=pathlib.Path(__file__).resolve().parent
def rows(name):return [json.loads(l) for l in (out/(name+'.jsonl')).read_text().splitlines()]
def actual(name):return [x for x in rows(name) if x.get('result')]
a=actual('invitation'); b=actual('repeat')
assert a[-1]['reply']=='I should prefer your own account of the matter.'
assert b[-1]['reply']=='Yes, you mentioned that.'
findings=[]
for name,file,eligible in [('invitation-probes','probes.json',True),('repeat-probes','repeat-probes.json',False)]:
 inputs=json.loads((here/file).read_text()); obs={(r['case'],r['arm']):r for r in actual(name)}
 for x in inputs:
  target=eligible and x['target']; old=obs[x['id'],'baseline']; new=obs[x['id'],'candidate']
  fields=lambda r:(r['reply'],r['audit']['intent'])
  expected=('Then let us leave it undecided.','personal_account_ack')
  pair=dict(context=name,case=x['id'],input=x['sixth'],target=target,baseline=fields(old),candidate=fields(new),
    baseline_pass=fields(old)==expected if target else True,candidate_pass=fields(new)==expected if target else fields(new)==fields(old))
  if target: assert new['audit']['intent']=='personal_account_ack' and new['ack']['acknowledged']
  findings.append(pair)
after=actual('after-uncertainty')
print(json.dumps(dict(tested_pairs=len(findings),targets=sum(r['target'] for r in findings),
 baseline_pass=sum(r['baseline_pass'] for r in findings),candidate_pass=sum(r['candidate_pass'] for r in findings),
 non_target_unchanged=sum(not r['target'] and r['candidate_pass'] for r in findings),
 signed_turns=len(a)+len(b)+2*len(findings)+len(after)+len(actual('smoke')),
 matches=findings,follow_on=[dict(case=r['case'],reply=r['reply'],intent=r['audit']['intent']) for r in after]),indent=2))
assert all(r['candidate_pass'] for r in findings)
assert {r['case']:r['audit']['intent'] for r in after}['departure']=='departure_ack'
assert {r['case']:r['audit']['intent'] for r in after}['repeat']!='personal_account_ack'
