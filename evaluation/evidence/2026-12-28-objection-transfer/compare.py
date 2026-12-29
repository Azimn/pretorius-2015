import json,collections,pathlib
p=pathlib.Path(__file__).parent
def read(name):
    rows=[json.loads(l) for l in (p/name).read_text().splitlines()]
    for r in rows:
        r['trace'].pop('elapsed_ms',None)
        r.pop('mode',None)
    return rows
a,b=read('before.jsonl'),read('after.jsonl')
assert len(a)==len(b)
changed=[(x,y) for x,y in zip(a,b) if x!=y]
assert all(y['visitor'].startswith('target-') and x['trace']['route']=='repair' for x,y in changed)
counts=collections.Counter(y['trace']['route'] for x,y in changed)
assert counts=={'opinion_challenge':12,'challenge_evidence':12}
assert all(r['trace']['calls']==0 for r in a+b)
print(json.dumps(dict(visits=len(set(x['visitor'] for x in a)),turns=len(a),changed=counts,unchanged=len(a)-len(changed),calls=0),indent=2))
