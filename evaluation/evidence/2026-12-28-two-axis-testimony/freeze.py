import json,hashlib,pathlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-competing-reports/cases.json').read_text())
relations=['The second account was copied from the first.','The witnesses made separate observations.','I do not know whether one account was copied from the other.']
bases=['They observed the same thing but interpreted it differently.','The witnesses disagree about what they actually saw.','I cannot tell whether the disagreement concerns observation or interpretation.']
verify='Have you established which account is correct?'
cases={}
for i in range(6):
 for a in ('report','counter'):
  for stage in ('assessment','source','threshold'):
   stem=old[f'{i}-{a}-{stage}-positive-0'][:-2]
   r=relations[i%3];b=bases[(i//2)%3]
   prefix=f'{i}-{a}-{stage}'
   cases[prefix+'-positive-relation-first']=stem+[r,b,verify,'What do you think of gin before breakfast?']
   cases[prefix+'-positive-basis-first']=stem+[b,r,verify,'What do you think of gin before breakfast?']
   cases[prefix+'-negative-quote']=stem+[r,'She said "'+b+'"',verify]
   cases[prefix+'-negative-switch']=stem+[r,'What do you think of gin before breakfast?',b,verify]
   cases[prefix+'-negative-repeat']=stem+[r,r,verify]
   cases[prefix+'-negative-fresh']=[r,b,verify]
data=json.dumps(cases,indent=2)+'\n';(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
