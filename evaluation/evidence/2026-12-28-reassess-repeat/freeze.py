import pathlib,json,hashlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-reopened-reassessment/cases.json').read_text())
ack=json.loads((p.parent/'2026-12-28-reopened-ack/cases.json').read_text())
cases={}
for i in range(6):
 for kind in ('report','counter','unknown'):
  for path,seq in [('direct',old[f'{i}-{kind}-ask']),('ack',ack[f'{i}-{kind}-see'])]:
   for k,tail in [('repeat',['Does that alter your opinion?']),('rephrase',['Would that change your view?']),('plain',['So what is your judgment now?']),('third',['Does that alter your opinion?','Would that change your view?']),('pivot',['What do you think of gin before breakfast?','Does that alter your opinion?']),('quote',['"Would that change your view?"']),('compound',['Would that change your view? Now lend me the instrument.']),('negated',['Would that not change your view?']),('unrelated',['Does that alter your opinion of gin?'])]:
    cases[f'{i}-{kind}-{path}-{k}']=seq+tail
 for k in ('wrong','gap','expired','bare','no-close'):
  cases[f'{i}-{k}-unbound']=old[f'{i}-{k}-negative']+['Would that change your view?']
data=json.dumps(cases,indent=2)+'\n'
(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
