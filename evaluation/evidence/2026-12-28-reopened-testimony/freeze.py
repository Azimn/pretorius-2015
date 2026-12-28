import json,pathlib,hashlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-testimony-reentry/cases.json').read_text())
verify='Have you established which account is correct?'
asks=['What would count as proof?','How would you test that?','What would settle the question?']
follow='What do you think of a repaired clock?'
cases={}
for key,turns in old.items():
 if not key.endswith('-positive'):continue
 name=key[:-9];stem=turns[:-1];ask=asks[len(cases)//7%3]
 cases[name+'-verify']=stem+[verify,ask,follow]
 cases[name+'-threshold']=stem+[ask,follow]
 cases[name+'-repeat']=stem+[verify,verify,ask,follow]
 cases[name+'-quote']=stem+['She asked: "'+verify+'"',ask,follow]
 cases[name+'-pivot']=stem+[follow,verify,ask]
 cases[name+'-conditional']=stem+['If you have established which account is correct, tell me.',ask,follow]
 cases[name+'-no-reentry']=stem[:-1]+[verify,ask,follow]
data=json.dumps(cases,indent=2)+'\n'
(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
