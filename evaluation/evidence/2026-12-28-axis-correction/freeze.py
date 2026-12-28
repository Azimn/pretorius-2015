import pathlib,json,hashlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-two-axis-testimony/cases.json').read_text())
r=['Actually, the witnesses made separate observations.','Actually, both accounts came from the same notebook.','Actually, I cannot establish whether the witnesses observed independently.']
b=['Correction: The observations themselves differ.','Correction: The accounts disagree about the interpretation, not the observation.','Correction: It is unclear whether they saw different things or drew different conclusions.']
cases={}
for i in range(6):
 for order in ('relation-first','basis-first'):
  stem=old[f'{i}-report-assessment-positive-{order}'][:-2]
  for j,q in enumerate((r[i%3],b[i%3])):
   name=f'{i}-{order}-{j}'
   cases[name+'-positive']=stem+[q,'Have you established which account is correct?','What do you think of gin before breakfast?']
   cases[name+'-quote']=stem+['She said "'+q+'"','Have you established which account is correct?']
   cases[name+'-expired']=stem+['What do you think of gin before breakfast?',q]
   cases[name+'-fresh']=[q,'Have you established which account is correct?']
data=json.dumps(cases,indent=2)+'\n'
(p/'cases.json').write_text(data)
(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
