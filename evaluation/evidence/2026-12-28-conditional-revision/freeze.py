import json,pathlib,hashlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-inspection-followup/cases.json').read_text())
cases={}
for i in range(6):
 for kind in ('report','negative','unknown','doc'):
  prefix=old[f'{i}-{kind}']
  for name,q in [('revise','Does that alter your opinion?'),('close','Then I shall leave the question open.'),('quote','"Does that alter your opinion?"'),('compound','Does that alter your opinion? And will you lend me the apparatus?'),('unrelated','What do you think of a tall tower as a place to work?'),('expired','I see.'),('assert','That changes your opinion.')]:
   cases[f'{i}-{kind}-{name}']=prefix+[q]+(['Does that alter your opinion?'] if name=='expired' else [])
 for name,q in [('revise','Would that change your view?'),('close','Let us leave the matter unresolved.')]:
  cases[f'{i}-transfer-{name}']=old[f'{i}-report']+[q]
data=json.dumps(cases,indent=2)+'\n'
(p/'cases.json').write_text(data)
(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
