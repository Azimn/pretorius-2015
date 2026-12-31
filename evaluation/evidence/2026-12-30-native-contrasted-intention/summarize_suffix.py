import pathlib,sys,json
root=pathlib.Path(sys.argv[1]);data={};guards=[];changes=[]
for f in sorted((root/'suffix').glob('*.jsonl')):
 def read(p):
  rows=[json.loads(x) for x in p.read_text().splitlines()]
  v=[r for r in rows if r.get('case_verdict')]
  t=[r for r in rows if r.get('result')]
  assert len(v)==len(t)==1
  return dict(verdict=v[0],turn=t[0])
 b,c=read(root/'suffix-base'/f.name),read(f)
 assert b['turn']['actor']==c['turn']['actor']
 same=(b['verdict']['actual'],b['verdict']['line'])==(c['verdict']['actual'],c['verdict']['line'])
 data[f.stem]=dict(baseline=b,revised=c,unchanged=same)
 if c['verdict']['expected'] in ('stay_ack','destination_ack'):changes.append(c['verdict']['pass_'] and not same)
 else:guards.append(same)
print(json.dumps(dict(metrics=dict(matched=len(data),baseline_frozen_passes=sum(v['baseline']['verdict']['pass_'] for v in data.values()),revised_frozen_passes=sum(v['revised']['verdict']['pass_'] for v in data.values()),positive_repairs=sum(changes),controls_unchanged=sum(guards),guard_count=len(guards),actual_suffix_turns=2*len(data)),cases=data),indent=2))
