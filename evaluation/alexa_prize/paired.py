"""Compare the existing public recovery policy with its opt-in competitor."""
import json
import sys
from pathlib import Path
from collections import Counter
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pach import Individual
from pach_unified import RecollectionVisit

def main():
    cases = json.loads((ROOT / 'evaluation/conversation_probes.json').read_text(encoding='utf-8'))['cases']
    outputs = {}
    for enabled in (False, True):
        name = 'competition' if enabled else 'control'
        rows = []
        for case in cases:
            visit = RecollectionVisit(Individual(), 'visitor')
            visit.public_competition = enabled
            for turn, text in enumerate(case['turns'], 1):
                reply, trace = visit.turn(text)
                assert trace['calls'] == 0
                rows.append(dict(case=case['id'], turn=turn, input=text, reply=reply, trace=trace))
        outputs[name] = rows
    summary = {k: dict(turns=len(v), routes=dict(Counter(r['trace']['route'] for r in v)), competing=sum(len(r['trace'].get('public_candidates', [])) > 1 for r in v)) for k,v in outputs.items()}
    summary['changed_replies'] = sum(a['reply'] != b['reply'] for a,b in zip(outputs['control'],outputs['competition']))
    Path(sys.argv[1]).write_text(json.dumps(dict(summary=summary, transcripts=outputs), indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(summary, indent=2))
if __name__ == '__main__':
    main()
