"""Execute repertoire-wide entry tests and paired conversation diagnostics."""
import sys,json,time
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from pach import Individual
from pach_unified import RecollectionVisit
from pach_opinions500 import BANK, REJOINDERS
from pach_private_life import BANK as LIFE
from pach_grounding import safe
from emora_compact import CompactExperiment, PUBLIC, LABELS, entry
from extended_replay import target

def run_case(case):
    a,b=RecollectionVisit(Individual(),'visitor'),CompactExperiment()
    rows=[]
    for i,item in enumerate(case['turns'],1):
        raw,expected=item if isinstance(item,list) else (item,None)
        old,ot=a.turn(raw)
        new,nt=b.turn(raw)
        assert ot['calls']==nt['calls']==0
        wanted=target(expected) if expected and expected.split(':')[0] in {'opinion','story','why','challenge'} else None
        rows.append(dict(visit=case['id'],turn=i,input=raw,expected=expected,native_reply=old,
                         native_trace=ot,emora_reply=new,emora_trace=nt,
                         expected_route=(expected==nt['route']) if expected else None,
                         native_target=(wanted in old) if wanted else None,
                         emora_target=(bool(new and wanted in new)) if wanted else None))
    return rows

def summary(rows):
    return dict(turns=len(rows),native_repairs=sum(r['native_trace']['route']=='repair' for r in rows),
                emora_abstentions=sum(r['emora_trace']['route']=='abstain' for r in rows),
                expected_matches=sum(r['expected_route'] is True for r in rows),
                expected_turns=sum(r['expected_route'] is not None for r in rows),
                target_turns=sum(r['native_target'] is not None for r in rows),
                native_targets=sum(r['native_target'] is True for r in rows),
                emora_targets=sum(r['emora_target'] is True for r in rows))

def main():
    start=time.perf_counter()
    entries=[]
    for key,card in BANK.items():
        raw='What is your take on '+card.topic+'?'
        found=entry(raw)
        entries.append(dict(key=key,input=raw,result=found,guarded=not safe(raw)))
    groups={}
    for key,card in BANK.items():
        if card.group not in groups and entry('What is your take on '+card.topic+'?')==('opinion',key):
            groups[card.group]=key
    # Real graph execution in every opinion group, with read-only source target.
    group_cases=[dict(id='group:'+group,turns=[['What is your take on '+BANK[k].topic+'?','opinion:'+k]]) for group,k in groups.items()]
    fresh=json.loads(Path(__file__).with_name('compact_cases.json').read_text())
    exploratory=json.loads((ROOT/'evaluation/conversation_probes.json').read_text())['cases']
    groups_out=[r for c in group_cases for r in run_case(c)]
    fresh_out=[r for c in fresh for r in run_case(c)]
    exploratory_out=[r for c in exploratory for r in run_case(c)]
    result=dict(opinion_cards=len(BANK),public_cards=len(PUBLIC),restricted_cards=len(LIFE)-len(PUBLIC),
                entry_correct=sum(r['result']==('opinion',r['key']) for r in entries),
                entry_guarded=sum(r['guarded'] for r in entries),
                entry_wrong=sum(r['result'] is not None and r['result']!=('opinion',r['key']) for r in entries),
                normalization_collisions=sum(len(v)>1 for v in LABELS.values()),
                group_execution=summary(groups_out),fresh_diagnostics=summary(fresh_out),
                prior_exploratory=summary(exploratory_out),elapsed_seconds=round(time.perf_counter()-start,2),calls=0)
    Path(sys.argv[1]).write_text(json.dumps(dict(summary=result,entry_sweep=entries,groups=groups_out,
        fresh=fresh_out,exploratory=exploratory_out),indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(result,indent=2))
    for r in fresh_out:
        print(r['input'],'\n NATIVE:',r['native_reply'],'\n EMORA:',r['emora_reply'])
    # No wrong-topic routing. A guard or collision may intentionally abstain.
    assert result['entry_wrong']==0
    assert len(groups)==20 and all(r['expected_route'] for r in groups_out)
    assert all(r['expected_route'] for r in fresh_out),[(r['input'],r['expected'],r['emora_trace']) for r in fresh_out if not r['expected_route']]
if __name__=='__main__':
    main()
