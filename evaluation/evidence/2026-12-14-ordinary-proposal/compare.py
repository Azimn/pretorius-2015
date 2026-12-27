"""Compare emitted speech and all routing fields other than elapsed time."""
from collections import defaultdict
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile

E = Path(__file__).resolve().parent
ROOT = E.parents[2]
MODES = ("hybrid-integrated-acoustic-correction-offline",
         "hybrid-integrated-ordinary-proposal-offline")


def read(path):
    with (gzip.open(path, 'rt') if path.suffix == '.gz' else path.open()) as f:
        return [json.loads(line) for line in f]


def changes(before, after):
    assert len(before) == len(after)
    out = []
    calls = 0
    for a, b in zip(before, after):
        calls += a['trace']['calls'] + b['trace']['calls']
        for row in (a, b):
            row.pop('mode', None)
            row['trace'].pop('elapsed_ms', None)
        assert all(a[k] == b[k] for k in ('visitor', 'turn', 'input'))
        if a != b:
            out.append((a['visitor'], a['turn']))
    assert calls == 0
    return out


def main():
    control_sources = {
        label: E.parent / '2026-12-10-acoustic-correction' / (label + '-base.jsonl.gz')
        for label in ('broad', 'old-1', 'old-2')
    }
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for label, src in control_sources.items():
            inputs = defaultdict(list)
            for row in read(src):
                inputs[row['visitor']].append(row['input'])
            path = work / 'cases.json'
            path.write_text(json.dumps(inputs))
            for i, mode in enumerate(MODES):
                out = work / f'{label}-{i}.jsonl'
                subprocess.run([sys.executable, 'evaluation/pach_visit.py', '--mode', mode,
                                '--cases', str(path), '--output', str(out)], cwd=ROOT, check=True)
                with (E / (out.name + '.gz')).open('wb') as target:
                    with gzip.GzipFile(filename='', mode='wb', fileobj=target, mtime=0) as packed:
                        packed.write(out.read_bytes())
            left, right = (read(work / f'{label}-{i}.jsonl') for i in range(2))
            changed = changes(left, right)
            assert not changed, changed
            print(label, len(left), 'pairs, unchanged')
    fixed = read(E / 'baseline.jsonl')
    targets = changes(fixed, read(E / 'candidate.jsonl'))
    assert {name for name, _ in targets} == {'fit/elliptical', 'fit/explicit', 'fit/other_words', 'fit/compact'}
    print('fixed', len(fixed), 'pairs, changed', targets)
    live = read(E / 'visit-baseline.jsonl')
    assert not changes(live, read(E / 'visit-candidate.jsonl'))
    print('adaptive matched replay', len(live), 'pairs, unchanged')


if __name__ == '__main__':
    main()
