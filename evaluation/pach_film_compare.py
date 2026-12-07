"""Run fixed film conversation probes and optional frozen adaptive controls."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from evaluation.pach_adaptive import Visitor
from evaluation.pach_ordinary_compare import run
from pach_film_opinions import FILM_OPINIONS, FilmOpinionVisit
from pach_individual import INDIVIDUAL, IndividualVisit

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--probes",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--visitors",type=Path)
    a=p.parse_args()
    a.output.mkdir()
    probes=json.loads(a.probes.read_text())
    goals=json.loads(a.visitors.read_text()) if a.visitors else None
    for label, engine in ((INDIVIDUAL,IndividualVisit),(FILM_OPINIONS,FilmOpinionVisit)):
        run(probes.items(),engine,a.output/f"fixed-{label}.jsonl")
        if not goals:
            continue
        cards={c["key"]:c for c in goals["cards"]}
        for cohort in sorted(set(x["cohort"] for x in goals["visitors"])):
            people=[(x["key"],Visitor(x,cards)) for x in goals["visitors"] if x["cohort"]==cohort]
            assert len(people)==4
            run(people,engine,a.output/f"adaptive-{cohort}-{label}.jsonl",True)

if __name__=="__main__":
    main()
