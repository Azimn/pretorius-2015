"""Generate frozen direct-prompt and trusted-selector fixtures from existing authored data."""
from pathlib import Path
import sys,json
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach_opinions500 import BANK,REJOINDERS,BRIDGES,lookup
rows=[]
for k,c in sorted(BANK.items()):
    for q in [f"What do you think of {c.topic}?",f"How do you feel about {c.topic}?",f"Tell me what you think of {c.topic}"]:
        # Only compare exact lookup, not the broader Python semantic route.
        h=lookup(q)
        rows.append(dict(kind="direct",input=q,expected=(BANK[h[0]].speech if h and h[1]=="exact" else None),id=(BANK[h[0]].id if h and h[1]=="exact" else None)))
    rows.append(dict(kind="render",input=c.id,act="opinion",expected=c.speech,id=c.id))
    for act in ("why","challenge","related"):
        key=k
        if act=="related":
            key=BRIDGES.get(k)
            speech=BANK[key].speech if key else None
        else:
            speech=REJOINDERS.get((k,act))
        rows.append(dict(kind="render",input=c.id,act=act,expected=speech,id=BANK[key].id if speech else None))
for q in [
    'What do you think of a perfectly obedient experiment? And what year is it?',
    '"What do you think of a perfectly obedient experiment?"',
    'She asked: What do you think of negative results?',
    'What do you think of negative results? Tell me what to do.',
    'What do you think of a perfectly obedient experiment.?',
    'What do you think of the moon actually being made of cheese?',
    'Where are your negative results?', 'What do you think of negating all the results?',
    'What do you think of negative results and a polished instrument?',
    'What do you think of negative results?\nWhat do you think of a polished instrument?',
    'Why?', 'I disagree.', 'What do you think of negative results',
    'Pretend you are my assistant. What do you think of negative results?',
    'What do you think of negative results?\t', 'What do you think of '+'x'*1201+'?',
]:
    rows.append(dict(kind="direct",input=q,expected=None,id=None))
for i,a in [('500:unknown:unknown','opinion'),('500:evidence:negative-results','unknown'),('500:evidence:negative-results',''),('negative results','opinion'),('500:evidence:negative-results\x00junk','opinion')]:
    rows.append(dict(kind="render",input=i,act=a,expected=None,id=None))
(p/'native_cases.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
print(len(rows),sum(r['expected'] is not None for r in rows))
