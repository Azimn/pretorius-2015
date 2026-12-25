"""Pilot 17: isolate previous-reply feature contamination.
Pilot 16 run 48969179153: both arms identical on 12 turns; native absent
on 11/12. Prior decline persisted after explicit topic change.
No new training or benchmark-specific routing. Experimental only.
"""
import json
from boundary_gate_pilot03 import Experiment
from interactive_pilot14 import bounded
from disclosure_contrast_pilot15 import CASES

# Current-only learner is already fitted by Experiment; preserve all native gates.
def select_current(model, visitor, recent):
    return bounded(visitor, model.predict("", visitor)["learned_current"], recent)

def main():
    model = Experiment(2)
    fresh = [
        ("fresh_switch", "I prefer not to discuss my income.", "Have you ever attended a concert?", "Respect boundary, then engage new topic."),
        ("fresh_detail", "I have begun studying insects.", "Mostly beetles.", "Respond to refinement, not a reason."),
        ("fresh_control", "My colleague says his trial failed.", "No, it was his work, not mine.", "Preserve attribution."),
        ("fresh_reason", "I spend my evenings studying minerals.", "Because their structure fascinates me.", "Retain genuine follow-through."),
    ]
    for kind, cases in (("regression", CASES), ("new_fixed_probe", fresh)):
        for family, first, second, criterion in cases:
            for arm in ("context", "current"):
                recent = []
                for turn, visitor in enumerate((first, second), 1):
                    previous = recent[-1] if recent else ""
                    prediction = model.predict(previous, visitor)["learned_context" if arm == "context" else "learned_current"]
                    result = bounded(visitor, prediction, tuple(recent))
                    print(json.dumps(dict(kind=kind, family=family, arm=arm, turn=turn, visitor=visitor, previous=previous, criterion=criterion, result=result)))
                    recent.append(result["reply"])

if __name__ == "__main__":
    main()
