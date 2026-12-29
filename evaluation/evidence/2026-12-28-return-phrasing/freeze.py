"""Freeze author-aware recombinations before implementing the new recognizer."""
import sys,pathlib,json,hashlib
p=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach_testimony_reentry import return_topic
from pach_two_suspensions import TwoSuspensionsVisit
from pach import Individual
old=json.loads((p.parent/'2026-12-28-two-suspensions/cases.json').read_text())
blocks=[(k,v) for k,v in old.items() if k.endswith('-earlier')]
cases={};expected={}
def add(n,qs,route=None,topic=None):
    cases[n]=qs;expected[n]={'route':route,'topic':topic}
for i,(name,qs) in enumerate(blocks[::2]):
    v=TwoSuspensionsVisit(Individual(),name);releases=[]
    for j,q in enumerate(qs[:-2]):
        _,t=v.turn(q)
        if t.get('route')=='testimony_release' or t.get('testimony_release_custody'):
            releases.append((j,t['topic']))
    assert len(releases)==2
    (first,a),(second,b)=releases
    assert a==return_topic(qs[-2]) and a!=b
    for kind,cut,topic in [('single',first,a),('earlier',second,a),('latest',second,b)]:
        prefix=qs[:cut+1]
        for f,pattern in enumerate((
            'Can we go back to what the witnesses said about {}?',
            'Could we revisit the accounts concerning {}?',
            "I'd like to go back to the testimony about {}.",
            'Let us return to what the witnesses said about {}.',
        )):
            q=pattern.format(topic)
            route='earlier_testimony_reentry' if kind=='earlier' else 'testimony_reentry'
            add(f'{i}-{kind}-{f}',prefix+[q,'Have you established which account is correct?'],route,topic)
            if f==0:
                add(f'{i}-{kind}-quoted',prefix+['She asked: "'+q+'"'],None)
                add(f'{i}-{kind}-negated',prefix+['I do not think we should go back to what the witnesses said about '+topic+'.'],None)
                add(f'{i}-{kind}-compound',prefix+[q+' And have you proved it?'],None)
                add(f'{i}-{kind}-other',prefix+[pattern.format('an unrecorded excursion')],None)
    add(f'{i}-uncertain',qs[:-2]+['I forget what we decided.','Can we go back to what the witnesses said about '+a+'?'])
    add(f'{i}-expire',qs[:-2]+['What do you think of a repaired clock?']*33+['Can we go back to what the witnesses said about '+a+'?'])
    add(f'{i}-fresh',['Can we go back to what the witnesses said about '+a+'?'])
    add(f'{i}-old-canonical',qs)
for name,d in [('cases.json',cases),('expected.json',expected)]:
    (p/name).write_text(json.dumps(d,indent=2)+'\n')
(p/'freeze.sha256').write_text(''.join(hashlib.sha256((p/n).read_bytes()).hexdigest()+'  '+n+'\n' for n in ('cases.json','expected.json')))
print(len(cases),sum(len(v) for v in cases.values()))
