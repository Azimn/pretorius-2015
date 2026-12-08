"""Paired, authored diagnostic conversations; not a blinded quality rating."""
import json
import sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from pach import Individual
from pach_unified import RecollectionVisit
from pach_opinions500 import BANK,REJOINDERS
from pach_private_life import BANK as LIFE
from emora_extended import Experiment

def target(tag):
    parts=tag.split(':')
    if parts[0]=='opinion':
        return BANK[parts[1]].speech
    if parts[0] in {'why','challenge'}:
        return REJOINDERS[parts[1],parts[0]]
    if parts[0]=='story':
        card=LIFE[parts[1]]
        return card.opening[0] if parts[2]=='opening' else card.detail[int(parts[3])]
    return None

def main():
    cases=json.loads(Path(__file__).with_name('extended_cases.json').read_text())
    rows=[]
    for case in cases:
        native=RecollectionVisit(Individual(),'visitor')
        exp=Experiment()
        for i,(raw,expected) in enumerate(case['turns'],1):
            a,ta=native.turn(raw)
            b,tb=exp.turn(raw)
            assert ta['calls']==tb['calls']==0
            wanted=target(expected)
            rows.append(dict(visit=case['id'],turn=i,input=raw,expected=expected,
                             native_reply=a,native_trace=ta,emora_reply=b,emora_trace=tb,
                             emora_expected=tb['route']==expected,
                             native_authored_target=(wanted in a) if wanted else None,
                             emora_authored_target=(wanted in b) if wanted and b else (False if wanted else None)))
    assert all(r['emora_expected'] for r in rows),[(r['input'],r['expected'],r['emora_trace']) for r in rows if not r['emora_expected']]
    summary=dict(turns=len(rows),visits=len(cases),emora_routes=dict(Counter(r['emora_trace']['route'].split(':')[0] for r in rows)),
                 native_routes=dict(Counter(r['native_trace']['route'] for r in rows)),
                 emora_expected=sum(r['emora_expected'] for r in rows),
                 authored_targets=sum(r['native_authored_target'] is not None for r in rows),
                 native_exact_authored_targets=sum(r['native_authored_target'] is True for r in rows),
                 emora_exact_authored_targets=sum(r['emora_authored_target'] is True for r in rows),
                 calls=0)
    Path(sys.argv[1]).write_text(json.dumps(dict(summary=summary,turns=rows),indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(summary,indent=2))
    for r in rows:
        print(f"{r['visit']}:{r['turn']} {r['input']}\n NATIVE: {r['native_reply']}\n EMORA: {r['emora_reply']}")
if __name__=='__main__':
    main()
