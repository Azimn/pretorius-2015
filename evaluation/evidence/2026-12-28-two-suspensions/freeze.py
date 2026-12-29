import json,pathlib,hashlib,re,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_habit_release_custody import HabitReleaseCustodyVisit
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-habit-release-custody/cases.json').read_text())
cases={}
for name,turns in old.items():
 if not name.endswith('-habit'):continue
 starts=[i for i,q in enumerate(turns) if q.startswith('What do you think of ') and i+1<len(turns) and turns[i+1]=='Why?']
 if len(starts)!=2:continue
 first,second=starts
 v=HabitReleaseCustodyVisit(Individual(),name)
 stops=[]
 for i,q in enumerate(turns):
  _,t=v.turn(q)
  if t["route"]=="testimony_release" or t.get("testimony_release_custody"):stops.append(i)
 if len(stops)!=2:continue
 a,b=stops
 target=next(q for q in turns[a+1:second] if q.startswith(('May we return','I should like to')))
 nexttarget=next(q for q in turns[b+1:] if q.startswith(('May we return','I should like to')))
 visit=turns[:a+1]+turns[second:b+1]
 # Previously unknown opinion inside the second inquiry is replaced by an existing recognized unrelated topic.
 visit=[q if q!='What do you think of a generous patron?' else 'What do you think of gin before breakfast?' for q in visit]
 cases[name+'-earlier']=visit+[target,'Have you established which account is correct?']
 cases[name+'-latest']=visit+[nexttarget,'Have you established which account is correct?']
 cases[name+'-uncertain']=visit+['I forget which accounts we meant.',target]
 cases[name+'-quoted']=visit+['She asked: "'+target+'"',target]
 cases[name+'-repeat']=visit+[target,target]
 cases[name+'-expire']=visit+['What do you think of a repaired clock?']*33+[target]
raw=json.dumps(cases,indent=2)+'\n'
(p/'cases.json').write_text(raw);(p/'freeze.sha256').write_text(hashlib.sha256(raw.encode()).hexdigest()+'  cases.json\n')
print(len(cases))
