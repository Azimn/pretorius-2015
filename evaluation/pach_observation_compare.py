"""Fixed science probes and unchanged response-contingent visits, two offline arms."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from evaluation.pach_adaptive import Visitor
from evaluation.pach_ordinary_compare import run
from pach_habits import HABITS,HabitVisit
from pach_observation import OBSERVATION,ObservationVisit
from pach_reference import REFERENCE,ReferenceVisit
from pach_individual import INDIVIDUAL,IndividualVisit

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--visitors",type=Path,required=True)
    p.add_argument("--probes",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    args.output.mkdir()
    probes=json.loads(args.probes.read_text())
    goals=json.loads(args.visitors.read_text())
    cards={c["key"]:c for c in goals["cards"]}
    for name, mode in ((HABITS,HabitVisit),(OBSERVATION,ObservationVisit),(REFERENCE,ReferenceVisit),(INDIVIDUAL,IndividualVisit)):
        run(probes.items(),mode,args.output/f"fixed-{name}.jsonl")
        for cohort in sorted(set(p["cohort"] for p in goals["visitors"])):
            people=[(p["key"],Visitor(p,cards)) for p in goals["visitors"] if p["cohort"]==cohort]
            assert len(people)==4
            run(people,mode,args.output/f"adaptive-{cohort}-{name}.jsonl",True)

if __name__=="__main__":
    main()
