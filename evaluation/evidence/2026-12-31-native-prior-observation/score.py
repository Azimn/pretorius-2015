import json
from pathlib import Path
modes=['ordinary','before','after','after-changed','both','other-social']
def load(arm,mode):
 rows=[json.loads(x) for x in Path(f'{arm}-{mode}.jsonl').read_text().splitlines()]
 turns=[(x['reply'],x['audit']['intent']) for x in rows if x.get('result')]
 assert len(turns)==4 and rows[-1]['case_verdict']
 return turns
good=('I should prefer your own account of the matter.','reported_speech_ack')
results=[]
for mode in modes:
 a,b=load('baseline',mode),load('candidate',mode)
 assert a[:3]==b[:3]
 if mode=='after':
  assert a[-1]!=good and b[-1]==good
 else: assert a==b
 if mode in ('ordinary','before','after'):
  assert b[-1]==good
 else: assert b[-1]!=good
 results.append(dict(mode=mode,baseline=a,candidate=b))
print(json.dumps({'eligible_baseline':2,'eligible_candidate':3,'eligible_total':3,'unchanged_control_conversations':5,'unchanged_turns':23,'total_matched_turns':24,'cases':results},indent=2))
