import json
def rows(name):return [json.loads(x) for x in open(name)]
m=[x['verdict'] for x in rows('matched.jsonl') if 'verdict' in x]
assert len(m)==4
assert all(x['advance_admitted'] and not x['prepared_recoverable'] and x['heard']==0 for x in m if x['arm']=='candidate')
assert all(not x['advance_admitted'] and x['prepared_recoverable'] and x['heard']==1 for x in m if x['arm']=='guard')
h=rows('healthy.jsonl')
p={arm:[(x['step'],x['reply'],x['audit']['intent']) for x in h if x.get('result') and x['arm']==arm] for arm in ['candidate','guard']}
assert len(p['candidate'])==4 and p['candidate']==p['guard']
s=[x for x in rows('social-resume.jsonl') if x.get('case_verdict')]
assert len(s)==1 and s[0]['pass_']
c=[x for x in rows('continued.jsonl') if x.get('case_verdict')]
assert len(c)==2
print(json.dumps(dict(matched=m,healthy=p,recovered_social=s,extra_sense_continuation=c),indent=2))
