import pathlib,json,hashlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-axis-correction/cases.json').read_text())
moves=["Let us leave the question for now.","I would rather not discuss that any more.","Can we set this matter aside?","Let's talk about something else.","We can put this inquiry aside for the moment.","I'd prefer to leave it undecided."]
follow='What do you think of gin before breakfast?'
verify='Have you established which account is correct?'
cases={}
for i in range(6):
 for order in ('relation-first','basis-first'):
  for phase,n in [('pair',3),('corrected',2),('verified',1)]:
   stem=old[f'{i}-{order}-{i%2}-positive'][:-n]
   q=moves[i]
   name=f'{i}-{order}-{phase}'
   cases[name+'-positive']=stem+[q,follow]
   cases[name+'-quote']=stem+['She said "'+q+'"',follow]
   cases[name+'-conditional']=stem+['If the evidence changes, '+q[0].lower()+q[1:],follow]
   cases[name+'-expired']=stem+[follow,q]
   cases[name+'-fresh']=[q,follow]
   cases[name+'-not-release']=stem+['I would rather keep discussing this.',verify,follow]
data=json.dumps(cases,indent=2)+'\n';(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
