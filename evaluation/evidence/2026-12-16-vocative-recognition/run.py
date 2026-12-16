"""Reproduce the opted-in recognition comparison and retain original inputs."""
from collections import defaultdict
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from pach import Individual
from pach_ordinary_proposal import OrdinaryProposalVisit, VocativeVisit

def rows(path):
    with (gzip.open(path, 'rt') if path.suffix == '.gz' else path.open()) as f:
        return [json.loads(line) for line in f]

def source_cases(path):
    out = defaultdict(list)
    for row in rows(path):
        out[row["visitor"]].append(row["input"])
    return out

def execute(typ, cases, adaptive=False):
    records = []
    for name, moves in cases.items():
        v = typ(Individual(), name)
        last = ""
        for index, move in enumerate(moves, 1):
            branch = "fixed"
            if adaptive and len(move) == 3:
                hit = move[0] in last.lower()
                text, branch = (move[1], "responsive") if hit else (move[2], "fallback")
            else:
                text = move[0] if adaptive else move
            last, trace = v.turn(text)
            assert v.history[-1] == (text, last)
            assert trace["calls"] == 0
            trace.pop("elapsed_ms", None)
            records.append(dict(visitor=name, turn=index, input=text, reply=last, branch=branch, trace=trace))
    return records

def save(out, name, data):
    body = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in data)
    if name.endswith(".gz"):
        (out / name).write_bytes(gzip.compress(body.encode(), mtime=0))
    else:
        (out / name).write_text(body)

def main(out):
    out.mkdir(exist_ok=True)
    old = HERE.parent / "2026-12-14-ordinary-proposal"
    diagnostics = json.loads((HERE.parent / "2026-12-15-vocative-transfer/cases.json").read_text())
    fresh = json.loads((HERE / "fresh.json").read_text())
    for case_name, cases, adaptive in (
        ("legacy", {f"{key}/{name}": moves for key in ("broad", "old-1", "old-2")
                    for name, moves in source_cases(old / f"{key}-1.jsonl.gz").items()}, False),
        ("diagnostic", diagnostics, False), ("fresh", fresh, True),
    ):
        left, right = [execute(typ, cases, adaptive) for typ in (OrdinaryProposalVisit, VocativeVisit)]
        for name, data in (("before", left), ("after", right)):
            save(out, f"{case_name}-{name}.jsonl" + (".gz" if case_name == "legacy" else ""), data)
        print(case_name, len(left), "turns per arm;",
              "repair", sum(x["trace"]["route"]=="repair" for x in left), "=>",
              sum(x["trace"]["route"]=="repair" for x in right))
        for a,b in zip(left, right):
            assert (a["visitor"],a["turn"]) == (b["visitor"],b["turn"])
            if a != b:
                print(a["visitor"], a["turn"], repr(a["input"]), "=>", repr(b["input"]))
                print("  ", a["trace"]["route"], repr(a["reply"]), "=>", b["trace"]["route"], repr(b["reply"]))

if __name__ == '__main__':
    main(Path(sys.argv[1]))
