"""Pure diagnostic. Feed canonicalized inputs only to a separate replay arm."""
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

E = Path(__file__).resolve().parent
ROOT = E.parents[2]
MODE = 'hybrid-integrated-ordinary-proposal-offline'
TRAILING = re.compile(r', Doctor([.!?])$', re.I)


def normalized(text):
    # Do not treat speech after a sentence boundary, quoted words or a name
    # outside the exact comma-delimited suffix as direct address.
    if any(q in text for q in ('"', '‘', '’', '“', '”')) or re.search(r'[.!?].', text):
        return text
    return TRAILING.sub(r'\1', text)


def main(outdir):
    outdir.mkdir(exist_ok=True)
    cases = json.loads((E / 'cases.json').read_text())
    patched = {key: [normalized(t) for t in turns] for key, turns in cases.items()}
    with TemporaryDirectory() as tmp:
        for label, inputs in (('raw', cases), ('normalized', patched)):
            path = Path(tmp) / f'{label}.json'
            path.write_text(json.dumps(inputs))
            subprocess.run([sys.executable,'evaluation/pach_visit.py','--mode',MODE,'--cases',
                            str(path),'--output',str(outdir / f'{label}.jsonl')],
                           cwd=ROOT, check=True)
    read = lambda label: [json.loads(s) for s in (outdir / f'{label}.jsonl').read_text().splitlines()]
    left, right = read('raw'), read('normalized')
    assert len(left) == len(right)
    for a, b in zip(left, right):
        assert (a['visitor'],a['turn']) == (b['visitor'],b['turn'])
        assert a['trace']['calls'] == b['trace']['calls'] == 0
        if a['input'] != b['input'] or a['reply'] != b['reply']:
            print(a['visitor'],a['turn'], a['trace']['route'], '=>',b['trace']['route'])
            print('  input:', a['input'], '=>', b['input'])
            print('  reply:', a['reply'], '=>', b['reply'])


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
