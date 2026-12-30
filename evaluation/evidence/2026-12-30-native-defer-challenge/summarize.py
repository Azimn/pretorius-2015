import sys,json,pathlib
d=pathlib.Path(sys.argv[1]);r=[json.loads(l) for l in (d/'matched.jsonl').open()]
rows={(x['arm'],x['case'],x['step']):x for x in r if x.get('result')}
arms=('defer-why','defer-challenge')
base={(k[1],k[2]):x for k,x in rows.items() if k[0]==arms[0]}
new={(k[1],k[2]):x for k,x in rows.items() if k[0]==arms[1]}
assert base.keys()==new.keys()
assert len(base)==76
changes=[]
for k,a in base.items():
 b=new[k]
 def policy(x):
  i=x['intent']
  return None if not i else {k:i.get(k) for k in ('actor','tick','intent','status','source','content_sha256','question_spans','declaration_act','resolved_tick')}
 assert a['selected']==b['selected'] and policy(a)==policy(b),(k,a,b)
 if (a['reply'],a['audit']['intent'])!=(b['reply'],b['audit']['intent']):
  assert k[1]==2 and b['audit']['intent']=='deferred_reply_challenge' and a['audit']['intent'] in ('declaration_uncertainty_reply','uncertainty_reply'),(k,a,b)
  assert a['audit']['intent']!=b['audit']['intent']
  assert base[(k[0],1)]['reply']=='Not just now, if you please.'
  assert b['reply']=="You needn't approve; I shall leave it there for now."
  assert b['audit'].get('reply_opinion_id') is None
  changes.append(dict(case=k[0],step=k[1],before=a['reply'],after=b['reply'],before_intent=a['audit']['intent'],after_intent=b['audit']['intent']))
assert {x['case'] for x in changes}=={'heldout-consent','challenge-fresh-0','challenge-fresh-1','challenge-fresh-2'},changes
v=[x for x in r if x.get('case_verdict')]
cold=[json.loads(l) for l in (d/'cold.jsonl').open()]
print(json.dumps(dict(matched_lines=len(base),unchanged=len(base)-len(changes),changes=changes,development_expectations={arm:{'pass':sum(x['pass_'] for x in v if x['arm']==arm),'total':sum(x['arm']==arm for x in v)} for arm in arms},cold_valid=sum(x['expected'] and x['new'] for x in cold),cold_invalid=sum(not x['expected'] and not x['new'] for x in cold),failures=[x for x in v if not x['pass_']]),indent=2))
