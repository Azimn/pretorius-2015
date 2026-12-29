import json,pathlib,collections
p=pathlib.Path(__file__).resolve().parent
def read(f):return [json.loads(x) for x in (p/f).read_text().splitlines()]
a,b,c=map(read,("before.jsonl","after.jsonl","cli.jsonl"))
for x in c:x["trace"].pop("elapsed_ms",None)
assert len(a)==len(b)==len(c)
assert all((x["case"],x["turn"],x["input"],x["reply"],x["trace"])==(y["visitor"],y["turn"],y["input"],y["reply"],y["trace"]) for x,y in zip(b,c))
changed=[(x,y) for x,y in zip(a,b) if x!=y]
assert all(x["case"].startswith("positive-") and x["trace"]["route"]=="repair" for x,y in changed)
counts=collections.Counter(y["trace"]["route"] for x,y in changed)
assert counts=={"opinion_challenge":15,"challenge_evidence":15}
assert all(x==y for x,y in zip(a,b) if x["case"].startswith("control-"))
assert all(r["trace"]["calls"]==0 for r in a+b)
print(json.dumps(dict(visits=len(set(x["case"] for x in a)),turns=len(a),changed=dict(counts),unchanged=len(a)-len(changed),cli_parity=len(c),calls=0),indent=2))
