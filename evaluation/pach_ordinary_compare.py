"""Execute fixed probes and the unchanged response-conditioned dev cohorts."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evaluation.pach_adaptive import Visitor
from pach import Individual
from pach_integrated import IntegratedVisit, OFFLINE
from pach_ordinary import OrdinaryVisit, ORDINARY


def run(cases, visit_factory, path, adaptive=False):
    with path.open("x", encoding="utf-8") as out:
        for name, inputs in cases:
            visitor = visit_factory(Individual(), name)
            spoken = None
            for i in range(30 if adaptive else len(inputs)):
                text, choice, topic = inputs.next(spoken) if adaptive else (inputs[i], "fixed", None)
                spoken, trace = visitor.turn(text)
                assert trace["calls"] == 0, trace
                row = {"visitor": name, "turn": i+1, "input": text, "reply": spoken,
                       "visitor_decision": choice, "topic": topic, "trace": trace}
                out.write(json.dumps(row, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    fixed = json.loads(args.cases.read_text(encoding="utf-8"))
    goals = json.loads((Path(__file__).parent/"pach_adaptive_goals.json").read_text(encoding="utf-8"))
    cards = {c["key"]: c for c in goals["cards"]}
    for arm, make in [(OFFLINE, lambda i, k: IntegratedVisit(i, k, OFFLINE)), (ORDINARY, OrdinaryVisit)]:
        run(fixed.items(), make, args.output / f"fixed-{arm}.jsonl")
        for cohort in (1,2):
            profiles = [(p["key"], Visitor(p, cards)) for p in goals["visitors"] if p["cohort"] == cohort]
            run(profiles, make, args.output / f"adaptive-{cohort}-{arm}.jsonl", True)


if __name__ == "__main__":
    main()
