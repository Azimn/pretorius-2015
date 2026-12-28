import pathlib,json,hashlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-reopened-reassessment/cases.json').read_text())
cases={}
for i in range(6):
 for kind in ('report','counter','unknown'):
  seq=old[f'{i}-{kind}-ask'][:-1]
  ask='Does that alter your opinion?'
  for k,tail in [('see',['I see.',ask]),('understand',['I understand.',ask]),('double',['I see.','I understand.',ask]),('pivot',['I see.','What do you think of gin before breakfast?',ask]),('quote',['"I see."',ask]),('compound',['I see. Give me your instrument.',ask]),('negated',['I do not see.',ask]),('agreement',['I agree.',ask]),('bare',['I see.']),('repeat',['I see.',ask,ask])]:
   cases[f'{i}-{kind}-{k}']=seq+tail
 for k in ('wrong','gap','expired','bare','no-close'):
  cases[f'{i}-{k}-unbound']=old[f'{i}-{k}-negative'][:-1]+['I see.',ask]
data=json.dumps(cases,indent=2)+'\n'
(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
