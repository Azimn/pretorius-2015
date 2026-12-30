import json,pathlib,gzip
inputs=['baseline.jsonl','candidate2.jsonl','regression2.jsonl','prefix-native.jsonl','suffix.jsonl']
data={}
for f in inputs:
 p=pathlib.Path(f)
 if not p.exists():continue
 rows=[]
 for l in p.read_text().splitlines():
  try:rows.append(json.loads(l))
  except json.JSONDecodeError:pass
 data[f]=rows
with gzip.open('evidence/raw-observed.json.gz','wt',encoding='utf-8') as f:json.dump(data,f,separators=(',',':'))
def outcomes(rows):return {x['case']:x for x in rows if x.get('case_verdict')}
def turns(rows,case):return [(x['step'],x['reply'],x['audit']['intent']) for x in rows if x.get('result') and x['case']==case]
base=outcomes(data['baseline.jsonl']);can=outcomes(data['candidate2.jsonl'])
pairs=[]
for case in base.keys()&can.keys():
 a=turns(data['baseline.jsonl'],case);b=turns(data['candidate2.jsonl'],case)
 pairs.append({'case':case,'baseline':base[case],'candidate':can[case],'matched_turns':len(a),'unchanged_turns':sum(x==y for x,y in zip(a,b)),'baseline_turns':a,'candidate_turns':b})
summary={'pairs':sorted(pairs,key=lambda x:x['case']),'prior_regression_completed':list(outcomes(data.get('regression2.jsonl',[])).values()),'prefix_completed':list(outcomes(data.get('prefix-native.jsonl',[])).values()),'suffix_completed':[x for x in data.get('suffix.jsonl',[]) if x.get('case_verdict')],'uncompleted_rows_present':True}
pathlib.Path('evidence/summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:([{'case':x['case'],'unchanged':x['unchanged_turns'],'baseline':x['baseline']['pass_'],'candidate':x['candidate']['pass_']} for x in v] if k=='pairs' else v) for k,v in summary.items()}))
