import json
from pathlib import Path
cases=[]
for prefix, modes, n in [('', ['ordinary','before','after','both','after-changed','two-changed','three','other-social'],4),('acct-', ['ordinary','both','two-changed'],6)]:
 for mode in modes:
  def load(arm):
   rows=[json.loads(x) for x in Path(f'{prefix}{arm}-{mode}.jsonl').read_text().splitlines()]
   turns=[(x['reply'],x['audit']['intent']) for x in rows if x.get('result')]
   assert len(turns)==n and rows[-1]['case_verdict'],(prefix,mode,arm,len(turns))
   return turns
  a,b=load('baseline'),load('candidate')
  expected=('Then I shall not detain you.','departure_ack') if prefix else ('I should prefer your own account of the matter.','reported_speech_ack')
  positive=mode in ('ordinary','before','after','both')
  if mode!='both':assert a==b,(prefix,mode,a,b)
  assert (b[-1]==expected)==positive,(prefix,mode,b)
  cases.append(dict(suite=prefix or 'report',mode=mode,eligible=positive,baseline=a,candidate=b,baseline_pass=(a[-1]==expected)==positive,candidate_pass=(b[-1]==expected)==positive))
total=sum(len(c['baseline']) for c in cases)
same=sum(x==y for c in cases for x,y in zip(c['baseline'],c['candidate']))
print(json.dumps(dict(matched_visits=len(cases),actual_turns=2*total,paired_turns=total,unchanged_paired_turns=same,baseline_pass=sum(c['baseline_pass'] for c in cases),candidate_pass=sum(c['candidate_pass'] for c in cases),cases=cases),indent=2))
