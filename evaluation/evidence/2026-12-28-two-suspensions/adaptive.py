"""Author-aware recombination: select next request from the actual release receipt."""
import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_habit_release_custody import HabitReleaseCustodyVisit
from pach_two_suspensions import TwoSuspensionsVisit
from pach_testimony_reentry import return_topic
cases=json.loads((p/'cases.json').read_text())
blocks=list((n,qs) for n,qs in cases.items() if n.endswith('-earlier'))
for i in range(6):
    n,qs=blocks[i*2];m,rs=blocks[(i*2+4)%len(blocks)]
    first=qs[:next(j for j,q in enumerate(qs[1:],1) if q.startswith("What do you think of ") and j+1<len(qs) and qs[j+1]=="Why?")]
    second=rs[:next(j for j,q in enumerate(rs[1:],1) if q.startswith("What do you think of ") and j+1<len(rs) and rs[j+1]=="Why?")]
    for cls in (HabitReleaseCustodyVisit,TwoSuspensionsVisit):
        v=cls(Individual(),"visitor-"+str(i));rows=[]
        def turn(q):
            a,t=v.turn(q);t.pop('elapsed_ms',None);rows.append(dict(input=q,reply=a,trace=t));return t
        for q in first:t=turn(q)
        if t['route']=='testimony_release' or t.get('testimony_release_custody'):
            earlier=t['topic']
            for q in second:t=turn(q)
            if (t['route']=='testimony_release' or t.get('testimony_release_custody')) and t['topic']!=earlier:
                t=turn("I should like to revisit the testimony about "+earlier+".")
                if t['route']=='earlier_testimony_reentry':
                    turn('Have you established which account is correct?')
        print(json.dumps(dict(visitor=i,arm=cls.__name__,rows=rows,complete=any(r['trace']['route']=='earlier_testimony_status' for r in rows))))
