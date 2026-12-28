import json,hashlib,pathlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-competing-reports/cases.json').read_text())
cases={}
for i in range(6):
 for a in ('report','counter'):
  for stage in ('assessment','source','threshold'):
   stem=old[f'{i}-{a}-{stage}-positive-0'][:-2]
   for k,q in enumerate(('The second account was copied from the first.','Both accounts came from the same notebook.','The witnesses made separate observations.','Each witness examined the apparatus separately.','I do not know whether one account was copied from the other.','I cannot establish whether the witnesses observed independently.')):
    cases[f'{i}-{a}-{stage}-positive-{k}']=stem+[q,'Have you established independent observations?','What do you think of gin before breakfast?']
   for k,q in enumerate(('The second account was not copied from the first.','Perhaps both accounts came from the same notebook.','The witnesses made separate observations and you must agree.','She said "The second account was copied from the first."','Both accounts came from different notebooks.')):
    cases[f'{i}-{a}-{stage}-negative-{k}']=stem+[q,'Have you established independent observations?']
   cases[f'{i}-{a}-{stage}-expired']=stem+['What do you think of gin before breakfast?','The second account was copied from the first.','Have you established independent observations?']
   cases[f'{i}-{a}-{stage}-fresh']=['The second account was copied from the first.','Have you established independent observations?']
data=json.dumps(cases,indent=2)+'\n';(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
