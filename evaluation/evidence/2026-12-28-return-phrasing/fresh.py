"""Response-contingent author-aware recombinations, new wording and blocks."""
import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_two_suspensions import TwoSuspensionsVisit
from pach_return_phrasing import ReturnPhrasingVisit
blocks=[(k,v) for k,v in json.loads((p.parent/'2026-12-28-two-suspensions/cases.json').read_text()).items() if k.endswith('-earlier')]
for i,(name,qs) in enumerate(blocks[1::2]):
    # Use other source blocks and a different return utterance from frozen cases.
    for cls in (TwoSuspensionsVisit,ReturnPhrasingVisit):
        v=cls(Individual(),'fresh-'+str(i));rows=[];topics=[]
        def turn(q):
            r,t=v.turn(q);t.pop('elapsed_ms',None);rows.append(dict(input=q,reply=r,trace=t));return t
        for q in qs[:-2]:
            t=turn(q)
            if t.get('route')=='testimony_release' or t.get('testimony_release_custody'):
                topics.append(t['topic'])
        assert len(topics)==2 and topics[0]!=topics[1]
        topic=topics[0] if i%2==0 else topics[1]
        pattern=('May we revisit the testimony about {}?' if i%2==0 else 'I would like to return to what the witnesses said about {}.')
        t=turn(pattern.format(topic))
        expected='earlier_testimony_reentry' if i%2==0 else 'testimony_reentry'
        complete=False
        if t['route']==expected and t.get('topic')==topic:
            t=turn('Have you established which account is correct?')
            complete=t['route']==('earlier_testimony_status' if i%2==0 else 'reopened_testimony_verification')
        print(json.dumps(dict(visitor=i,arm=cls.__name__,rows=rows,complete=complete)))
