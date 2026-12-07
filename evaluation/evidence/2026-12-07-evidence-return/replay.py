"""Run from the repository root: python <this file> NEW_OUTPUT_DIRECTORY."""
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(root))

from evaluation.pach_adaptive import Visitor
from evaluation.pach_ordinary_compare import run
from pach_evidence_return import EvidenceReturnVisit
from pach_opinions500 import OpinionBankVisit

if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir()
    fixed = json.loads(Path(__file__).with_name("probes.json").read_text())
    for label, make in (("bank", OpinionBankVisit), ("return", EvidenceReturnVisit)):
        run(fixed.items(), make, out / f"fixed-{label}.jsonl")
        for name, fixture in (
            ("broad", "evidence/2026-12-06-pach-habits/visitors.json"),
            ("older", "pach_adaptive_goals.json"),
        ):
            data = json.loads((root / "evaluation" / fixture).read_text())
            cards = {c["key"]: c for c in data["cards"]}
            visits = [(v["key"], Visitor(v, cards)) for v in data["visitors"]]
            run(visits, make, out / f"{name}-{label}.jsonl", True)
    for name in ("broad", "older"):
        def stable(arm):
            rows = (out / f"{name}-{arm}.jsonl").read_text().splitlines()
            return [(r["visitor"], r["turn"], r["input"], r["reply"],
                     r["trace"]["route"], r["trace"]["calls"])
                    for r in map(json.loads, rows)]
        a, b = stable("bank"), stable("return")
        assert a == b, name
        print(f"{name}: {len(a)} identical inputs, replies, routes and model-call counts")
