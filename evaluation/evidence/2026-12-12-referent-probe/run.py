"""Fixed-prefix explicit-referent proxy; capture all three arms through the CLI."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

E = Path(__file__).resolve().parent
cases = json.loads((E.parent / '2026-12-11-donor-replay/cases.json').read_text())
probes = json.loads((E / 'probes.json').read_text())
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--checkout', required=True, type=Path)
p.add_argument('--mode', default='hybrid-integrated-acoustic-correction-offline')
p.add_argument('--out', required=True, type=Path)
opt = p.parse_args()
opt.out.mkdir(parents=True, exist_ok=True)
out = opt.out.resolve()
paths = {}
for probe in probes:
    n = probe['turn']
    original = cases[probe['visit']][:n]
    for arm in ('original', 'explicit', 'contrast'):
        paths[probe['id'] + '/' + arm] = original[:-1] + [
            original[-1] if arm == 'original' else probe[arm]]
cases_file = out / 'inputs.json'
cases_file.write_text(json.dumps(paths, ensure_ascii=False, indent=2) + '\n')
raw = out / 'raw.jsonl'
subprocess.run([sys.executable, 'evaluation/pach_visit.py',
                '--mode', opt.mode, '--cases', str(cases_file),
                '--output', str(raw)], cwd=opt.checkout, check=True)
rows = [json.loads(line) for line in raw.read_text().splitlines()]
assert len(rows) == sum(map(len, paths.values()))
assert all(row['trace']['calls'] == 0 for row in rows)
receipts = []
for probe in probes:
    case, n = probe['id'], probe['turn']
    arms = {}
    for arm in ('original', 'explicit', 'contrast'):
        key = case + '/' + arm
        visit = [r for r in rows if r['visitor'] == key]
        assert [r['input'] for r in visit] == paths[key]
        assert [r['turn'] for r in visit] == list(range(1, n + 1))
        arms[arm] = visit
    sig = lambda visit: [(r['input'], r['reply'], r['trace']['route'])
                         for r in visit[:-1]]
    assert sig(arms['original']) == sig(arms['explicit']) == sig(arms['contrast'])
    receipts.append({'probe': case, 'target_turn': n,
                    'arms': {k: {f: v[-1][f] for f in ('input','reply','trace')}
                             for k, v in arms.items()}})
(out / 'targets.json').write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n')
