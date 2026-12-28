import json,pathlib,hashlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-source-status/cases.json').read_text())
cases={}
for i in range(6):
 for kind in ('report','counter','unknown'):
  for path,q in [('direct','direct'),('ack','status'),('repeat','basis')]:
   seq=old[f'{i}-{kind}-{path}-{q}']
   for tail,add in {
    'proof':['What would count as proof?'],
    'test':['How would you test that?'],
    'settle':['What would settle the question?'],
    'pivot':['What do you think of gin before breakfast?','What would count as proof?'],
    'quote':['"What would count as proof?"'],
    'compound':['What would count as proof? Now fetch the apparatus.'],
    'specific':['What would count as proof of the concert?'],
    'negated':['What would not count as proof?'],
    'repeat':['What would count as proof?','How would you test that?'],
   }.items():cases[f'{i}-{kind}-{path}-{tail}']=seq+add
 for k in ('wrong','gap','expired','bare','no-close'):
  cases[f'{i}-{k}-unbound']=old[f'{i}-{k}-unbound']+['What would count as proof?']
data=json.dumps(cases,indent=2)+'\n';(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
