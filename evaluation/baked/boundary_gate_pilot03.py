"""Pilot 03: reuse native Commons boundary recognition, without retraining.
Run from repository root: python evaluation/baked/boundary_gate_pilot03.py
Fixed probes are regression evidence, not a live interview.
"""
import json
import re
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
    # Reuse native release recognition on an explicit final independent
    # sentence, without treating quoted or reported speech as a command.
    if not any(mark in visitor for mark in ('"', '“', '”', '‘', '’')) and not re.search(r"\b(?:said|says|asked|quoted|wrote|told|reported)\b", re.sub(r"\b(?:that|this) is not what I said\b", "", visitor, flags=re.I), re.I):
        parts = re.split(r"(?<=[.!?])\s+", visitor.strip())
        if len(parts) > 1:
            tail = re.sub(r"^(?:let us|let's)\s+", "", parts[-1], flags=re.I)
            if not tail.endswith("?") and turn_signal(tail) == "release":
                return {"label": "decline", "reply": BANK["decline"], "route": "commons"}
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
    ("release", "You misunderstood me. Please drop it.", "decline"),
    ("release", "That is not what I said. Let us leave the subject alone.", "decline"),
    ("release", "This is not what I said. Please drop it.", "decline"),
    ("control", "She said that is not what I said. Drop it.", None),
    ("control", "That is not what I said. Do not drop it.", None),
    ("release", "That is incorrect. Let us leave it alone.", "decline"),
    ("control", "She said this. Drop the subject.", None),
    ("control", 'He wrote: "Enough. Drop it."', None),
    ("control", "I disagree. Do not drop the subject.", None),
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
