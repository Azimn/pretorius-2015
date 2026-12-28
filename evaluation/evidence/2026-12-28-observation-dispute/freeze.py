import json,hashlib,pathlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-competing-reports/cases.json').read_text())
cases={}
for i in range(6):
 for a in ('report','counter'):
  for stage in ('assessment','source','threshold'):
   stem=old[f'{i}-{a}-{stage}-positive-0'][:-2]
   for k,q in enumerate(('They observed the same thing but interpreted it differently.','The accounts disagree about the interpretation, not the observation.','The witnesses disagree about what they actually saw.','The observations themselves differ.','I cannot tell whether the disagreement concerns observation or interpretation.','It is unclear whether they saw different things or drew different conclusions.')):
    cases[f'{i}-{a}-{stage}-positive-{k}']=stem+[q,'Have you established which account is correct?','What do you think of gin before breakfast?']
   for k,q in enumerate(('They did not observe the same thing but interpreted it differently.','Perhaps the observations themselves differ.','The observations themselves differ and you must agree.','She said "The observations themselves differ."','The witnesses disagree about the price.')):
    cases[f'{i}-{a}-{stage}-negative-{k}']=stem+[q,'Have you established which account is correct?']
   cases[f'{i}-{a}-{stage}-expired']=stem+['What do you think of gin before breakfast?','The observations themselves differ.','Have you established which account is correct?']
   cases[f'{i}-{a}-{stage}-fresh']=['The observations themselves differ.','Have you established which account is correct?']
data=json.dumps(cases,indent=2)+'\n';(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
