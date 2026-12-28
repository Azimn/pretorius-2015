import pathlib,json,hashlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-unresolved-return/cases.json').read_text())
cases={}
for i in range(6):
 for kind in ('report','counter','transfer'):
  seq=old[f'{i}-{kind}']
  for k,tail in [('ask',['Does that alter your opinion?']),('view',['Would that change your view?']),('pivot',['What do you think of gin before breakfast?','Does that alter your opinion?']),('quote',['"Does that alter your opinion?"']),('compound',['Does that alter your opinion? And give me the instrument.']),('repeat',['Does that alter your opinion?','Does that alter your opinion?']),('close',['Let us leave the matter unresolved.'])]:
   cases[f'{i}-{kind}-{k}']=seq+tail
 for k in ('wrong','gap','expired','bare','no-close'):
  cases[f'{i}-{k}-negative']=old[f'{i}-{k}']+['Does that alter your opinion?']
 cases[f'{i}-unknown-ask']=old[f'{i}-report'][:-1]+[old[f'{i}-report'][11] if False else json.loads((p.parent/'2026-12-28-conditional-revision/cases.json').read_text())[f'{i}-unknown-close'][-2],'Does that alter your opinion?']
data=json.dumps(cases,indent=2)+'\n'
(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
