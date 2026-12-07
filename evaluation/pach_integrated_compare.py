"""Run fixed and bounded adaptive offline controls with no inference."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pach import Individual, Visit
from pach_legacy import LegacyVisit, LEGACY_MODE
from pach_listening import ListeningVisit, LISTENING_MODE
from pach_integrated import IntegratedVisit, OFFLINE, disable_model, forbidden_generator
from pach_adaptive import Visitor
from pach_rejoinder import RejoinderVisit

ROOT = Path(__file__).parent
MODES = ("pilot-offline", "legacy-offline", "listening-offline", "rejoinder-offline", OFFLINE)

def make(mode, individual, key):
    if mode == "pilot-offline":
        return Visit(individual, key, "hybrid-offline")
    if mode == "legacy-offline":
        return disable_model(LegacyVisit(individual, key, LEGACY_MODE, forbidden_generator))
    if mode == "listening-offline":
        return disable_model(ListeningVisit(individual, key, LISTENING_MODE, forbidden_generator))
    if mode == "rejoinder-offline":
        return RejoinderVisit(individual, key)
    return IntegratedVisit(individual, key, OFFLINE)

def run(mode, cases, path, adaptive=False):
    individual = Individual()
    with path.open("x", encoding="utf-8") as out:
        for key, inputs in cases:
            visit = make(mode, individual, key)
            prior = None
            for i in range(30 if adaptive else len(inputs)):
                q, decision, topic = inputs.next(prior) if adaptive else (inputs[i], "fixed", None)
                prior, trace = visit.turn(q)
                assert trace["calls"] == 0, trace
                out.write(json.dumps({"visitor":key,"mode":mode,"turn":i+1,
                    "input":q,"reply":prior,"trace":trace,"visitor_decision":decision,
                    "topic":topic}, ensure_ascii=False) + "\n")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    data = json.loads((ROOT / "pach_adaptive_goals.json").read_text(encoding="utf-8"))
    cards = {c["key"]: c for c in data["cards"]}
    fixed = ("pach_probes", "pach_composition_holdout", "pach_character_probes",
             "pach_legacy_probes", "pach_moral_probes", "pach_scientist_probes",
             "pach_listening_probes", "pach_integrated_probes")
    for mode in MODES:
        for name in fixed:
            cases = json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))
            run(mode, cases.items(), args.output / (name+"-"+mode+".jsonl"))
        for cohort in (1, 2):
            cases = [(p["key"], Visitor(p, cards)) for p in data["visitors"] if p["cohort"] == cohort]
            run(mode, cases, args.output / (f"adaptive-{cohort}-{mode}.jsonl"), True)

if __name__ == "__main__":
    main()
