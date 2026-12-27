"""Regenerate the three response-contingent control comparisons."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from evaluation.pach_adaptive import Visitor
from evaluation.pach_ordinary_compare import run
from pach_sensory_followthrough import SensoryFollowthroughVisit
from pach_sensory_inquiry import SensoryInquiryVisit

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path, help="new directory")
args = parser.parse_args()
args.output.mkdir()
for label, source, cohort in (
    ("broad", "evaluation/evidence/2026-12-06-pach-habits/visitors.json", 1),
    ("old-1", "evaluation/pach_adaptive_goals.json", 1),
    ("old-2", "evaluation/pach_adaptive_goals.json", 2),
):
    goals = json.loads((ROOT / source).read_text())
    cards = {card["key"]: card for card in goals["cards"]}
    arms = []
    for name, cls in (("base", SensoryInquiryVisit), ("candidate", SensoryFollowthroughVisit)):
        path = args.output / f"{label}-{name}.jsonl"
        people = [(p["key"], Visitor(p, cards)) for p in goals["visitors"] if p["cohort"] == cohort]
        run(people, cls, path, True)
        arms.append([
            (r["input"], r["reply"], r["trace"]["route"], r["trace"]["calls"])
            for r in map(json.loads, path.read_text().splitlines())
        ])
    assert len(arms[0]) == 120 and arms[0] == arms[1], label
    print(label, len(arms[0]), sum(row[2] == "repair" for row in arms[0]))
