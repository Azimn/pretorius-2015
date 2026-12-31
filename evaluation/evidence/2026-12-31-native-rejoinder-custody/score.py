import json
from pathlib import Path
cases=json.loads((Path(__file__).parent/'fixture.json').read_text())
def load(path):
    rows=[json.loads(x) for x in Path(path).read_text().splitlines()]
    out={}
    for c in cases:
        q=[(r['step'],r['reply'],r['audit']['intent']) for r in rows if r.get('result') and r['case']==c['id']]
        assert len(q)==7 and [r[0] for r in q]==list(range(1,8))
        assert len([r for r in rows if r.get('case_verdict') and r['case']==c['id']])==1
        out[c['id']]=q
    return out
a,b=load('baseline.jsonl'),load('candidate.jsonl')
results=[]
for c in cases:
    x,y=a[c['id']],b[c['id']]
    assert x[:6]==y[:6]
    def ok(q):
        if c['expected']=='not_account': return q[-1][2] not in ('personal_account_ack','departure_ack')
        return q[-1][1:]==(c['line'],c['expected'])
    assert ok(y),(c['id'],y)
    if c['id'] in ('other-actor','intervening','quoted','same-kind-limit','canonical-departure'):assert x==y,(c['id'],x,y)
    results.append(dict(id=c['id'],baseline=x,candidate=y,baseline_pass=ok(x),candidate_pass=ok(y)))
print(json.dumps(dict(matched_visits=len(cases),actual_turns=14*len(cases),identical_pairs=sum(x==y for c in results for x,y in zip(c['baseline'],c['candidate'])),baseline_pass=sum(c['baseline_pass'] for c in results),candidate_pass=sum(c['candidate_pass'] for c in results),cases=results),indent=2))
