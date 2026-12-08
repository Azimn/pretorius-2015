"""Paired native thread comparison without an upstream dependency."""
import json,sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from pach import Individual
from pach_unified import RecollectionVisit
from pach_opinions500 import BANK,REJOINDERS
from pach_private_life import BANK as LIFE

def target(tag):
    if not tag: return None
    p=tag.split(':')
    if p[0]=='opinion': return BANK[p[1]].speech
    if p[0] in {'why','challenge'}: return REJOINDERS[p[1],p[0]]
    if p[0]=='story':
        c=LIFE[p[1]]
        return c.opening[0] if p[2]=='opening' else c.detail[int(p[3])]
    return None

def paired(cases):
    rows=[]
    for case in cases:
        a,b=RecollectionVisit(Individual(),'visitor'),RecollectionVisit(Individual(),'visitor')
        a.public_thread_continuity=False
        for i,item in enumerate(case['turns'],1):
            raw,expected=item if isinstance(item,list) else (item,None)
            x,xt=a.turn(raw)
            y,yt=b.turn(raw)
            assert xt['calls']==yt['calls']==0
            wanted=target(expected)
            rows.append(dict(visit=case['id'],turn=i,input=raw,expected=expected,
                control=x,candidate=y,control_trace=xt,candidate_trace=yt,
                control_target=bool(wanted and wanted in x) if wanted else None,
                candidate_target=bool(wanted and wanted in y) if wanted else None))
    return rows

def summarize(rows):
    return dict(turns=len(rows),control_repairs=sum(r['control_trace']['route']=='repair' for r in rows),
        candidate_repairs=sum(r['candidate_trace']['route']=='repair' for r in rows),
        candidate_thread_turns=sum(r['candidate_trace']['route']=='public_thread' for r in rows),
        target_turns=sum(r['control_target'] is not None for r in rows),
        control_targets=sum(r['control_target'] is True for r in rows),
        candidate_targets=sum(r['candidate_target'] is True for r in rows),
        changed=sum(r['control']!=r['candidate'] for r in rows))

def main():
    sets={'extended':json.loads(Path(__file__).with_name('extended_cases.json').read_text()),
          'compact':json.loads(Path(__file__).with_name('compact_cases.json').read_text()),
          'exploratory':json.loads((ROOT/'evaluation/conversation_probes.json').read_text())['cases']}
    outputs={k:paired(v) for k,v in sets.items()}
    summary={k:summarize(v) for k,v in outputs.items()}
    Path(sys.argv[1]).write_text(json.dumps(dict(summary=summary,transcripts=outputs),indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))
    for name,rows in outputs.items():
        for r in rows:
            if r['candidate_trace']['route']=='public_thread':
                print(name,r['visit'],r['turn'],r['input'],'\n CONTROL:',r['control'],'\n CANDIDATE:',r['candidate'])
    assert summary['extended']['candidate_targets']>summary['extended']['control_targets']
    assert summary['compact']['candidate_targets']>summary['compact']['control_targets']
if __name__=='__main__':
    main()
