import json,pathlib,hashlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-testimony-release/cases.json').read_text())
topics=['discovery named for its sponsor','perfectly obedient experiment','apprentice who talks back','discoveries made by amateurs','genteel coercion','tall tower as a place to work']
templates=['May we return to the question of {}?','I should like to return to the question of {}.','May we return to the accounts concerning {}?','I should like to revisit the testimony about {}.']
follow='What do you think of gin before breakfast?'
pivot='What do you think of a repaired clock?'
cases={}
for i,topic in enumerate(topics):
 for j,order in enumerate(('relation-first','basis-first')):
  for k,phase in enumerate(('pair','corrected','verified')):
   name=f'{i}-{order}-{phase}'
   stem=old[name+'-positive'][:-1]
   q=templates[(i+j+k)%len(templates)].format(topic)
   wrong=templates[(i+j+k)%len(templates)].format(topics[(i+1)%6])
   gap=[follow] if (i+j+k)%2 else [follow,pivot]
   cases[name+'-positive']=stem+gap+[q,follow]
   cases[name+'-quoted']=stem+gap+['She asked: "'+q+'"',follow]
   cases[name+'-conditional']=stem+gap+['If we have time, '+q[0].lower()+q[1:],follow]
   cases[name+'-wrong']=stem+gap+[wrong,follow]
   cases[name+'-expired']=stem+[follow]*9+[q,follow]
   cases[name+'-fresh']=gap+[q,follow]
   cases[name+'-no-release']=stem[:-1]+gap+[q,follow]
   cases[name+'-repeat']=stem+gap+[q,q,follow]
data=json.dumps(cases,indent=2)+'\n';(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
