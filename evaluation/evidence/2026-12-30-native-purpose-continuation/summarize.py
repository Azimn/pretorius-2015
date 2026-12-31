import json,sys,pathlib
root=pathlib.Path(sys.argv[1])
def results(name):
 return [x for x in map(json.loads,(root/(name+'.jsonl')).open()) if x.get('result')]
prefix=results('prefix')
d=results('destination');s=results('stay')
assert len(prefix)==5 and len(d)==len(s)==1
assert d[0]['audit']['intent']=='destination_ack' and s[0]['audit']['intent']=='stay_ack'
a=results('destination-probes');b=results('stay-probes')
assert len(a)==len(b)==6
pairs=[]
for x,y in zip(a,b):
 assert x['case']==y['case']
 pairs.append(dict(case=x['case'],actor=x['actor'],destination_reply=x['reply'],destination_intent=x['audit']['intent'],stay_reply=y['reply'],stay_intent=y['audit']['intent'],identical=x['reply']==y['reply'] and x['audit']['intent']==y['audit']['intent']))
print(json.dumps(dict(actual_signed_turns=len(prefix)+len(s)+len(d)+len(a)+len(b),matched_pairs=pairs,identical=sum(x['identical'] for x in pairs),destination_generic_greeting=sum(x['audit']['intent']=='question' and x['reply'].startswith('Good day.') for x in a),stay_generic_greeting=sum(x['audit']['intent']=='question' and x['reply'].startswith('Good day.') for x in b),question_answer_continuation_count=sum(x['audit']['intent']!='question' for x in a if x['case'] in ['direct','elliptical']),note='Exact output and routing observations, not human quality scores.'),indent=2))
