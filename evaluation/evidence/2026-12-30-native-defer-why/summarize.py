import pathlib,json,sys
p=pathlib.Path(sys.argv[1])
def load(file): return [json.loads(l) for l in (p/file).read_text().splitlines()]
def turns(rows,arm): return {(x['case'],x['step']):x for x in rows if x.get('result') and x['arm']==arm}
rows=load('matched.jsonl');old,new=turns(rows,'deferral'),turns(rows,'defer-why')
assert old.keys()==new.keys()
changes=[]
for k,y in new.items():
 x=old[k]
 assert x['selected']==y['selected']
 assert (x['intent'] or {}).get('intent')==(y['intent'] or {}).get('intent')
 if x['reply']!=y['reply'] or x['audit']['intent']!=y['audit']['intent']:
  assert x['audit']['intent']=='uncertainty_reply' and y['audit']['intent']=='deferred_reply_why'
  assert k[1]==2 and new[(k[0],1)]['audit']['intent']=='deferred_reply_ack'
  assert y['reply']=='I have nothing to add on the subject just now.'
  changes.append(dict(case=k[0],step=k[1],before=x['reply'],after=y['reply'],before_intent=x['audit']['intent'],after_intent=y['audit']['intent']))
off=turns(load('flag-off.jsonl'),'defer-why-off')
for k,x in off.items(): assert (x['reply'],x['audit']['intent'])==(old[k]['reply'],old[k]['audit']['intent'])
cold=load('cold.jsonl');assert all(x['new']==x['expected'] and x['db_unchanged'] for x in cold)
verdicts=[x for x in rows if x.get('case_verdict')]
def count(a):return dict(passed=sum(x['pass_'] for x in verdicts if x['arm']==a),total=sum(x['arm']==a for x in verdicts))
def compact(x):return dict(case=x['case'],arm=x['arm'],step=x['step'],actor=x['actor'],reply=x['reply'],event_intent=(x['intent'] or {}).get('intent'),render_intent=x['audit']['intent'])
print(json.dumps(dict(matched_lines=len(old),unchanged=len(old)-len(changes),changes=changes,flag_off_parity=len(off),cold_valid=sum(x['expected'] for x in cold),cold_invalid=sum(not x['expected'] for x in cold),development_expectations={a:count(a) for a in ('deferral','defer-why')},failures=[x for x in verdicts if not x['pass_']],all_transcripts=[compact(x) for x in rows if x.get('result')]),indent=2))
