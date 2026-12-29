"""Re-evaluate every compatible earlier stored string-input case on both modes."""
import json,pathlib,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_comparison_conversation import ComparisonConversationVisit
from pach_sensory_comparison import SensoryComparisonVisit
count=0;changed=[];skipped=[]
for f in sorted(p.parent.glob('*/*.json')):
    if f.parent==p or f.name not in ('cases.json','probes.json','ack_cases.json','transfer.json'):continue
    d=json.loads(f.read_text())
    if not isinstance(d,dict):skipped.append(str(f.relative_to(p.parent)));continue
    for name,turns in d.items():
        if not isinstance(turns,list) or not all(isinstance(q,str) for q in turns):
            skipped.append(str(f.relative_to(p.parent))+':'+name);continue
        a,b=SensoryComparisonVisit(Individual(),name),ComparisonConversationVisit(Individual(),name)
        for q in turns:
            x,t=a.turn(q);y,u=b.turn(q)
            t.pop('elapsed_ms',None);u.pop('elapsed_ms',None)
            count+=1
            if (x,t)!=(y,u):changed.append([str(f.relative_to(p.parent)),name,q,x,y])
print(json.dumps(dict(turns=count,changed=changed,skipped=skipped),indent=2))
