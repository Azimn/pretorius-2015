import json,sys,pathlib,collections
p=pathlib.Path(__file__).parent
all_results={}
for name,fn,arm in [('baseline','trials.jsonl','challenge'),('candidate','candidate.jsonl','declaration'),('current','current-final.jsonl','declaration')]:
 rows=[json.loads(s) for s in (p/fn).read_text().splitlines()]
 results=[x for x in rows if x.get('result') and x['arm']==arm]; verdicts=[x for x in rows if x.get('case_verdict') and x['arm']==arm]
 commands=[x for x in rows if x.get('exe')=='build-'+arm and x.get('command')]
 # Baseline and candidate arms in trials share init; count separately per explicit exe.
 counts=collections.Counter((x['command'][0],x['code']) for x in commands)
 out={'verdicts':verdicts,'written':results,'cli_calls':len(commands),'invalid_ack':counts['certified-tower-expression-ack',2],'successful_ack_calls':counts['certified-tower-expression-ack',0],'preview_calls':counts['certified-tower-expression-preview',0]}
 all_results[name]=out
 print(name,len(verdicts),len(results),out['cli_calls'],out['invalid_ack'],out['successful_ack_calls'],out['preview_calls'])
 assert len(verdicts)==(4 if name=='current' else 22)
 assert all(x['pass_'] for x in verdicts)
(p/'transcripts.json').write_text(json.dumps(all_results,indent=2)+'\n')
