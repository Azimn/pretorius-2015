import json,pathlib,sys
p=pathlib.Path(sys.argv[1])
out={}
for ctx in ('destination','stay'):
 rows=[r for s in (p/(ctx+'-probes.jsonl')).read_text().splitlines() if (r:=json.loads(s)).get('result')]
 pairs={}
 for r in rows:pairs.setdefault(r['case'],{})[r['arm']]=dict(reply=r['reply'],intent=r['audit']['intent'],actor=r['actor'],event=r['question_event'],source=r['audit'].get('reported_speech_memory_id'),acknowledged=r['ack']['acknowledged'])
 targets={'direct','elliptical','negation','direct-heldout','elliptical-heldout'} if ctx=='destination' else set()
 for name,pair in pairs.items():
  b,c=pair['baseline'],pair['candidate']
  pair['target']=name in targets
  pair['baseline_pass']=b['intent']=='purpose_ack' if name in targets else b['intent']!='purpose_ack'
  pair['candidate_pass']=(c['intent']=='purpose_ack' if name in targets else (c['intent'],c['reply'])==(b['intent'],b['reply']))
  if name in targets:pair['candidate_pass'] &= c['source'] is not None and c['acknowledged']
 out[ctx]=pairs
assert all(p['candidate_pass'] for cases in out.values() for p in cases.values())
for name in ['preceding-controls','after-answer']:
 rows=[r for s in (p/(name+'.jsonl')).read_text().splitlines() if (r:=json.loads(s)).get('result')]
 pairs={}
 for r in rows:pairs.setdefault(r['case'],{})[r['arm']]=dict(reply=r['reply'],intent=r['audit']['intent'],actor=r['actor'],event=r['question_event'],source=r['audit'].get('reported_speech_memory_id'),acknowledged=r['ack']['acknowledged'])
 if name=='preceding-controls':
  assert len(pairs)==10 and all((v['baseline']['reply'],v['baseline']['intent'])==(v['candidate']['reply'],v['candidate']['intent']) for v in pairs.values())
 else:
  assert len(pairs)==2 and pairs['after-answer-repeat']['candidate']['intent']=='question' and pairs['after-answer-pivot']['candidate']['intent']=='grounded_opinion_reply'
 out[name]=pairs
print(json.dumps(out,indent=2))
