"""Run a matched fixed transfer and response-contingent 4x30 conversations."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from evaluation.pach_adaptive import Visitor
from evaluation.pach_ordinary_compare import run
from pach_habits import HABITS, HabitVisit
from pach_ordinary import ORDINARY, OrdinaryVisit

def main():
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("--visitors",type=Path,required=True)
    args.add_argument("--transfer",type=Path,required=True)
    args.add_argument("--output",type=Path,required=True)
    a=args.parse_args()
    a.output.mkdir()
    prompts=json.loads(a.transfer.read_text())
    goals=json.loads(a.visitors.read_text())
    cards={c["key"]:c for c in goals["cards"]}
    for name, cls in ((ORDINARY,OrdinaryVisit),(HABITS,HabitVisit)):
        run(prompts.items(),cls,a.output/f"fixed-{name}.jsonl")
        for cohort in sorted(set(p["cohort"] for p in goals["visitors"])):
            people=[(p["key"],Visitor(p,cards)) for p in goals["visitors"] if p["cohort"]==cohort]
            assert len(people)==4
            run(people,cls,a.output/f"adaptive-{cohort}-{name}.jsonl",True)

if __name__=="__main__":
    main()
