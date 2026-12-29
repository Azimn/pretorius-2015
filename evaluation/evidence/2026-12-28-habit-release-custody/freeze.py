import json,pathlib,hashlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-criteria-verification/cases.json').read_text())
cases={}
# Same two-topic visits now explicitly choose the ordinary social release; old formal paths retained as controls.
for name,turns in old.items():
 if not name.endswith('-two-topic'):continue
 cases[name+'-habit']= [("Let's talk about something else." if q in ("I would rather not discuss that any more.","Let us put the question aside for now.") else q) for q in turns]
 cases[name+'-old']=turns
 i=next((i for i,q in enumerate(cases[name+'-habit']) if q=="Let's talk about something else."),None)
 if i is None:continue
 for suffix,release in [('quoted','She said: "Let us talk about something else."'),('conditional','If we cannot settle it, let us talk about something else.'),('compound',"Let's talk about something else. What do you think of a repaired clock?"),('negated',"Let's not talk about something else.")]:
  t=cases[name+'-habit'][:];t[i]=release
  # End at first reentry/verification, avoiding a legitimate second release.
  end=next(j for j in range(i+1,len(t)) if t[j]=='Have you established which account is correct?')
  cases[name+'-'+suffix]=t[:end+1]
cases['no-inquiry']=["Let's talk about something else.","What do you think of gin before breakfast?","May we return to the question of discoveries made by amateurs?","What would count as proof?","Have you established which account is correct?"]
raw=json.dumps(cases,indent=2)+'\n';(p/'cases.json').write_text(raw);(p/'freeze.sha256').write_text(hashlib.sha256(raw.encode()).hexdigest()+'  cases.json\n')
