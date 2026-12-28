import json,pathlib,hashlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-reassess-repeat/cases.json').read_text())
cases={}
for i in range(6):
 for kind in ('report','counter','unknown'):
  for path in ('direct','ack','repeat'):
   seq=old[f'{i}-{kind}-{"direct" if path=="repeat" else path}-repeat']
   if path!='repeat':seq=seq[:-1]
   for tail,add in {
    'direct':['Did you see that yourself?'],
    'status':['Is that actually established?'],
    'basis':['Are you relying on my account?'],
    'pivot':['What do you think of gin before breakfast?','Did you see that yourself?'],
    'quoted':['"Did you see that yourself?"'],
    'compound':['Did you see that yourself? Bring me the instrument.'],
    'other':['Did you see the concert yourself?'],
    'negated':['Did you not see that yourself?'],
    'duplicate':['Did you see that yourself?','Are you relying on my account?'],
   }.items(): cases[f'{i}-{kind}-{path}-{tail}']=seq+add
 for k in ('wrong','gap','expired','bare','no-close'):
  cases[f'{i}-{k}-unbound']=old[f'{i}-{k}-unbound']+['Did you see that yourself?']
data=json.dumps(cases,indent=2)+'\n'
(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
