"""Compare the same authenticated inputs; refusal quality is not answer quality."""
import collections,json,sys,pathlib
base=pathlib.Path(sys.argv[1]);records=[json.loads(line) for line in (base/'matched.jsonl').read_text().splitlines()]
runs=collections.defaultdict(dict)
for r in records:
 if r.get('result'):runs[r['arm']][(r['case'],r['step'])]=r
old,new=runs['direct-initial'],runs['deferral']
assert old.keys()==new.keys()
changes=[];unchanged=0;defer_count=0
for k,o in old.items():
 n=new[k];oi=o['intent'];ni=n['intent']
 assert o['selected']==n['selected'],k
 # event IDs differ only if later state changed; compare actor, intent and step.
 assert (oi or {}).get('intent')==(ni or {}).get('intent'),k
 if n['audit']['intent']=='deferred_reply_ack':
  assert oi['intent']==ni['intent']=='defer',k
  assert oi['status']=='unresolved' and ni['status']=='responded',k
  assert n['reply']=='Not just now, if you please.',k
  assert o['reply']!=n['reply'],k
  defer_count+=1
 elif o['reply']==n['reply'] and o['audit']['intent']==n['audit']['intent']:
  unchanged+=1
 else: print('UNEXPECTED CHANGE',k,o['reply'],n['reply'],file=sys.stderr)
 if o['reply']!=n['reply'] or o['audit']['intent']!=n['audit']['intent']:
  changes.append(dict(case=k[0],step=k[1],old=o['reply'],new=n['reply'],original_policy=oi['intent'],old_status=oi['status'],new_status=ni['status']))
verdicts={a:dict(passed=sum(r['pass_'] for r in records if r.get('case_verdict') and r['arm']==a),total=sum(r.get('case_verdict',False) and r['arm']==a for r in records)) for a in runs}
fo=[json.loads(x) for x in (base/'flag-off.jsonl').read_text().splitlines()]
off=[x for x in fo if x.get('result')]
assert all(x['reply']==old[(x['case'],x['step'])]['reply'] and x['audit']['intent']==old[(x['case'],x['step'])]['audit']['intent'] for x in off)
print(json.dumps(dict(matched_lines=len(old),unchanged=unchanged,explicit_deferrals=defer_count,changes=changes,answer_verdicts=verdicts,flag_off_parity=len(off),all_transcripts=[dict(arm=a,case=k[0],step=k[1],reply=r['reply'],event_intent=(r['intent'] or {}).get('intent'),event_status=(r['intent'] or {}).get('status'),render_intent=r['audit']['intent']) for a,m in runs.items() for k,r in m.items()]),indent=2))
