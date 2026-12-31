import json
from pathlib import Path
def rows(file, key):
    return [x for l in Path(file).read_text().splitlines() if (x:=json.loads(l)).get(key)]
def pair(file):
    r=rows(file,'case_verdict')
    return { (x['arm'],x['case']):(x['actual'],x['line']) for x in r }
good=('personal_account_ack','Then let us leave it undecided.')
fallback=('question','Good day. What brings you to the tower today?')
results=[]
for mode in ('ordinary','before','after','before-changed','after-changed','other-social','neg-before','neg-after'):
    r=pair(mode+'.jsonl')
    cases=('literal','other-actor') if mode.startswith('neg-') else ('uncertain',)
    assert len(r)==2*len(cases)
    for case in cases:
        a,b=[r[x,case] for x in ('guard','repeat2')]
        want=good if mode in ('ordinary','before','after') else fallback
        assert b==want,(mode,case,b)
        assert a==(fallback if mode in ('before','after') else want),(mode,case,a)
        results.append(dict(mode=mode,case=case,baseline=a,candidate=b,changed=a!=b))
h=rows('healthy-repeat.jsonl','result')
a,b=[[ (x['step'],x['reply'],x['audit']['intent']) for x in h if x['arm']==arm] for arm in ('guard','repeat2')]
assert len(a)==4 and a==b
print(json.dumps(dict(matched=results,candidate_pass=len(results),baseline_pass=sum(not r['changed'] for r in results),healthy_unchanged=len(a)),indent=2))
