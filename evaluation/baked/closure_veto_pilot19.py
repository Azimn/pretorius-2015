"""Pilot 19: prevent ungrounded learned closure, preserving native gates.
Observed pilot 18 run 48991516510: interest misclassified as departure.
Fixed development probes, not live interviews or fresh holdout.
"""
import json
from boundary_gate_pilot03 import Experiment
from interactive_pilot14 import bounded

def select(visitor, prediction, recent):
    result = bounded(visitor, prediction, recent)
    if result["route"] == "learned" and result["label"] in {"depart", "decline"}:
        # Abstain rather than falsely terminate or infer a refusal.
        return dict(label="abstain", route="closure_veto",
                    reply="I'm afraid I haven't quite followed you.")
    return result

CASES = [
    ("I have begun studying insects.", "open"),
    ("I've recently taken an interest in ceramics.", "open"),
    ("I do not intend to leave yet.", "open"),
    ('She said "goodbye" to her brother.', "open"),
    ("I must go on examining the specimen.", "open"),
    ("I must be going.", "depart"),
    ("I would rather not discuss my finances.", "decline"),
    ("Do you enjoy music?", "open"),
]

def main():
    model = Experiment(2)
    for visitor, expected in CASES:
        prediction = model.predict("", visitor)["learned_context"]
        before = bounded(visitor, prediction, ())
        after = select(visitor, prediction, ())
        passed = (after["label"] not in {"depart", "decline"} if expected == "open"
                  else after["label"] == expected)
        print(json.dumps(dict(visitor=visitor, expected=expected, before=before,
                              after=after, passed=passed)), flush=True)
        assert passed
    # Explicitly exercise the veto even if a fitted model changes its prediction.
    for label in ("depart", "decline"):
        result = select("I collect antique maps.", dict(label=label, reply="unused"), ())
        assert result["route"] == "closure_veto"
    # Follow-up remains eligible for normal selection, not a forced closure.
    visitor = "Mostly beetles."
    previous = select(CASES[0][0], model.predict("", CASES[0][0])["learned_context"], ())
    prediction = model.predict(previous["reply"], visitor)["learned_context"]
    after = select(visitor, prediction, (previous["reply"],))
    print(json.dumps(dict(visitor=visitor, previous=previous, after=after)), flush=True)
    assert after["label"] not in {"depart", "decline"}

if __name__ == "__main__":
    main()
