import pathlib,json,hashlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-conditional-revision/cases.json').read_text())
topics=['discovery named for its sponsor','perfectly obedient experiment','apprentice who talks back','discoveries made by amateurs','genteel coercion','tall tower as a place to work']
cases={}
for i,topic in enumerate(topics):
 close=old[f'{i}-unknown-close']
 report=old[f'{i}-report-revise'][-2]
 counter=old[f'{i}-negative-revise'][-2]
 reopen=f'May we return to the question of {topic}?'
 pivot='What do you think of a generous patron?'
 for name,tail in [
 ('report',[pivot,reopen,report]),('counter',[pivot,reopen,counter]),
 ('reopen',[pivot,reopen]),('transfer',[pivot,f'I should like to return to the question of {topic}.',report]),
 ('wrong',[pivot,f'May we return to the question of {topics[(i+1)%6]}?',report]),
 ('quote',[pivot,'"'+reopen+'"',report]),('compound',[pivot,reopen+' And lend me your instrument.',report]),
 ('expired',[pivot]*10+[reopen,report]),('gap',[pivot,reopen,'I see.',report]),
 ('bare',[pivot,report]),('no-close',[])]:
  cases[f'{i}-{name}']=(close[:-1]+[pivot,reopen,report] if name=='no-close' else close+tail)
data=json.dumps(cases,indent=2)+'\n'
(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
