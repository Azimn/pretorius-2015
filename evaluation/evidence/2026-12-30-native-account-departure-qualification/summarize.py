import json,pathlib
data={}
for folder in ['raw','baseline-raw']:
 for p in sorted(pathlib.Path(folder).glob('*.jsonl')):
  rows=[]
  for l in p.read_text().splitlines():
   try: rows.append(json.loads(l))
   except json.JSONDecodeError: pass
  turns=[{'step':x['step'],'actor':x['actor'],'reply':x['reply'],'intent':x['audit']['intent'],'acknowledged':x['ack']['acknowledged']} for x in rows if x.get('result')]
  verdict=next((x for x in rows if x.get('case_verdict')),None)
  data[folder+'/'+p.name]={'turns':turns,'verdict':verdict,'raw_commands':sum('command' in r for r in rows)}
pairs=[]
for k,a in data.items():
 if not k.startswith('baseline-raw/') or not a['verdict']: continue
 b=data.get(k.replace('baseline-raw','raw',1))
 if b and b['verdict']: pairs.append({'case':a['verdict']['case'],'identical_reply_intents_and_actor':a['turns']==b['turns'],'baseline_pass':a['verdict']['pass_'],'candidate_pass':b['verdict']['pass_'],'turns':len(a['turns'])})
out={'records':data,'pairs':pairs,'completed_cases':sum(v['verdict'] is not None for v in data.values()),'full_turns':sum(len(v['turns']) for v in data.values())}
pathlib.Path('summary.json').write_text(json.dumps(out,indent=2)+'\n')
print({k:v for k,v in out.items() if k!='records'})
for k,v in data.items(): print(k,v['verdict'])
