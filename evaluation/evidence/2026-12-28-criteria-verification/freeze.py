import json,pathlib,hashlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-reopened-testimony/cases.json').read_text())
topics=['discovery named for its sponsor','perfectly obedient experiment','apprentice who talks back','discoveries made by amateurs','genteel coercion','tall tower as a place to work']
verify='Have you established which account is correct?'
asks=['What would count as proof?','How would you test that?','What would settle the question?']
pivot='What do you think of a repaired clock?'
cases={}
for i in range(6):
 for j,order in enumerate(('relation-first','basis-first')):
  phase=('pair','corrected','verified')[(i+j)%3]
  other=(i+1+j)%6
  second_order=('basis-first','relation-first')[j]
  a=old[f'{i}-{order}-{phase}-threshold'][:-2]
  b=old[f'{other}-{second_order}-{phase}-threshold'][:-2]
  ask=asks[(i+j)%3];ask2=asks[(i+j+1)%3]
  name=f'{i}-{order}'
  cases[name+'-two-topic']=a+[ask,verify,pivot]+b+[ask2,verify,pivot]
  cases[name+'-quoted']=a+[ask,'She asked: "'+verify+'"',verify,pivot]
  cases[name+'-pivot']=a+[ask,pivot,verify]
  cases[name+'-repeat']=a+[ask,ask,verify,pivot]
  cases[name+'-already-verified']=a+[verify,ask,verify,pivot]
  cases[name+'-without-threshold']=a+[pivot,verify,pivot]
raw=json.dumps(cases,indent=2)+'\n';(p/'cases.json').write_text(raw)
(p/'freeze.sha256').write_text(hashlib.sha256(raw.encode()).hexdigest()+'  cases.json\n')
