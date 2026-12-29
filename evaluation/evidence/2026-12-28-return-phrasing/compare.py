import json,collections,pathlib
p=pathlib.Path(__file__).parent
a,b,c,i=[[json.loads(x) for x in (p/f).read_text().splitlines()] for f in ('before.jsonl','after.jsonl','cli.jsonl','initial-after.jsonl')]
E=json.loads((p/'expected.json').read_text());C=json.loads((p/'cases.json').read_text())
assert len(a)==len(b)==len(c)==len(i)==6246
assert all((x['case'],x['turn'],x['input'],x['reply'])==(y['visitor'],y['turn'],y['input'],y['reply']) for x,y in zip(b,c))
assert all((x['case'],x['turn'],x['input'])==(y['case'],y['turn'],y['input']) for x,y in zip(a,b))
assert all(x['trace']['calls']==y['trace']['calls']==0 for x,y in zip(a,b))
changes=[(x,y) for x,y in zip(a,b) if x!=y]
assert len(changes)==144
assert not any(not E[x['case']]['route'] for x,y in changes)
selected=[(x,z,y) for x,z,y in zip(a,i,b) if E[x['case']]['route'] and x['turn']==len(C[x['case']])-1]
assert len(selected)==72
for x,z,y in selected:
    assert y['trace']['route']==E[y['case']]['route'] and y['trace']['topic']==E[y['case']]['topic']
    assert all(y['trace'][key] is False for key in ('verified_fact','evidence_received','independence_verified','opinion_changed','world_state_changed','commitment_created','question_resolved','assent_inferred'))
assert all(y['trace']['route'] in ('reopened_testimony_verification','earlier_testimony_status') for x,y in changes if y['turn']==len(C[y['case']]))
fresh=[json.loads(x) for x in (p/'fresh-results.jsonl').read_text().splitlines()]
r=dict(matched_turns=len(a),visits=len(E),exact_rows=len(a)-len(changes),positive_returns=len(selected),
       baseline_correct=sum(x['trace']['route']==E[x['case']]['route'] for x,z,y in selected),
       parser_only_correct=sum(z['trace']['route']==E[z['case']]['route'] for x,z,y in selected),
       candidate_correct=len(selected),route_changes={x+' -> '+y:n for (x,y),n in collections.Counter((a['trace']['route'],b['trace']['route']) for a,b in changes).items()},
       negative_and_original_unchanged_visits=sum(not e['route'] for e in E.values()),
       cli_equal=len(c),fresh={arm:sum(v['complete'] for v in fresh if v['arm']==arm) for arm in ('TwoSuspensionsVisit','ReturnPhrasingVisit')},fresh_per_arm=6)
(p/'metrics.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
