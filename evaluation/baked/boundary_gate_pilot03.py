"""Pilot 03: reuse native Commons boundary recognition, without retraining.
Run from repository root: python evaluation/baked/boundary_gate_pilot03.py
Fixed probes are regression evidence, not a live interview.
"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pach_commons import turn_signal
from pach_donor_access import propose
from teacher_ranker_pilot02 import Experiment, BANK

def gate(visitor, predicted):
    signal = turn_signal(visitor)
    if signal in {"release", "depart"} and not visitor.rstrip().endswith("?"):
        label = "decline" if signal == "release" else "depart"
        return {"label": label, "reply": BANK[label], "route": "commons"}
    move = propose(visitor, ())
    if move and not move.partial and move.key in {"release", "privacy", "leave"}:
        return {"label": "depart" if move.key == "leave" else "decline",
                "reply": move.speech, "route": "donor"}
    return dict(predicted, route="learned")

CASES = [
    ("release", "Please stop asking me questions.", "decline"),
    ("release", "Never mind the broken lantern.", "decline"),
    ("release", "I would rather not discuss my finances.", "decline"),
    ("depart", "I must be going.", "depart"),
    ("depart", "I shall leave you to your work.", "depart"),
    ("control", "She said goodbye to her sister.", None),
    ("control", "I do not want to leave now.", None),
    ("control", 'He said "drop the subject".', None),
    ("control", "I must go on testing the lens.", None),
    ("control", "May I have a glass of water before I go?", None),
    ("control", "Good evening.", None),
    ("control", "Goodbye?", None),
]
def main():
    model = Experiment(2)
    rows = []
    for family, visitor, expected in CASES:
        before = model.predict(BANK["failure"], visitor)["learned_context"]
        after = gate(visitor, before)
        passed = (after["route"] == "learned" if expected is None
                  else after["label"] == expected and after["route"] != "learned")
        rows.append(dict(family=family, visitor=visitor, expected=expected,
                         before=before, after=after, passed=passed))
    print(json.dumps(rows, indent=2))
    assert all(row["passed"] for row in rows)
if __name__ == "__main__":
    main()
