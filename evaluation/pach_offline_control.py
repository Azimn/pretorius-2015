"""Run model-disabled controls on the existing adaptive visitor goals."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evaluation.pach_adaptive import Visitor
from pach import Individual, Visit
from pach_listening import ListeningVisit, LISTENING_MODE

ROOT = Path(__file__).parent
MODES = ("hybrid-offline", "listening-disabled")


def prohibited_generator(*args, **kwargs):
    raise AssertionError("Model-disabled control attempted generation")


class ListeningDisabled(ListeningVisit):
    def __init__(self, individual, visitor):
        super().__init__(individual, visitor, LISTENING_MODE, prohibited_generator)

    def _call(self, text, guides, report, trace):
        # Preserve the inherited authored routes and repair policy.
        # This is an ablation, not a new fallback mechanism.
        trace["rejected"].append("model_disabled_ablation")
        trace["model_disabled"] = True
        return ""


def run(cohort, mode, output):
    data = json.loads((ROOT / "pach_adaptive_goals.json").read_text(encoding="utf-8"))
    cards = {c["key"]: c for c in data["cards"]}
    profiles = [p for p in data["visitors"] if p["cohort"] == cohort]
    assert len(profiles) == 4
    individual = Individual()
    counts = Counter()
    with output.open("x", encoding="utf-8") as out:
        for p in profiles:
            visitor = Visitor(p, cards)
            subject = (ListeningDisabled(individual, p["key"])
                       if mode == "listening-disabled"
                       else Visit(individual, p["key"], "hybrid-offline"))
            previous = None
            for turn in range(1, 31):
                q, decision, topic = visitor.next(previous)
                reply, trace = subject.turn(q)
                assert trace["calls"] == 0, trace
                counts["turns"] += 1
                counts["route:" + trace["route"]] += 1
                if trace.get("model_disabled"):
                    counts["blocked_residual_turns"] += 1
                if reply == previous:
                    counts["consecutive_exact_repeats"] += 1
                row = {"cohort": cohort, "visitor": p["key"], "mode": mode,
                       "turn": turn, "topic": topic, "visitor_decision": decision,
                       "input": q, "reply": reply, "trace": trace}
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
                previous = reply
    assert counts["turns"] == 120, counts
    return dict(counts)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cohort", type=int, choices=(1, 2), required=True)
    ap.add_argument("--mode", choices=MODES, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    print(json.dumps(run(args.cohort, args.mode, args.output), indent=2))
