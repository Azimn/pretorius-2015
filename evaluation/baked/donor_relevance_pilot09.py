"""Pilot 09: compare complete native donor proposals against ten-label learner.
No new repertoire; fixed probes are development regressions, not interviews.
Run from repo root: python evaluation/baked/donor_relevance_pilot09.py
"""
import json
from boundary_gate_pilot03 import gate, Experiment, propose

def select(visitor, predicted, recent):
    boundary = gate(visitor, predicted)
    if boundary["route"] != "learned":
        return boundary
    move = propose(visitor, tuple(recent))
    if move and not move.partial and move.speech not in recent:
        return {"label": move.key, "reply": move.speech, "route": "native_donor"}
    return boundary

CASES = [
    ("Could I have a cup of tea?", "tea"),
    ("Do you enjoy paintings?", "paintings"),
    ("Do you ever attend plays?", "theatre"),
    ("Do you enjoy music?", "music_taste"),
    ("What have you been reading lately?", "reading"),
    ("Do you always work so late?", "hours"),
    ("My sister enjoys music.", None),
    ("I do not enjoy music.", None),
    ('She asked "Do you enjoy music?"', None),
    ("Do you enjoy music? What is my name?", None),
]
def main():
    model = Experiment(2)
    rows = []
    for visitor, expected in CASES:
        predicted = model.predict("", visitor)["learned_context"]
        before = gate(visitor, predicted)
        after = select(visitor, predicted, ())
        passed = (after["route"] != "native_donor" if expected is None else
                  after["route"] == "native_donor" and after["label"] == expected)
        rows.append(dict(visitor=visitor, expected=expected, before=before,
                         after=after, passed=passed))
    visitor = "Do you enjoy music?"
    predicted = model.predict("", visitor)["learned_context"]
    first = select(visitor, predicted, ())
    repeat = select(visitor, predicted, (first["reply"],))
    rows.append(dict(visitor=visitor, kind="repeat_control", before=first,
                     after=repeat, passed=repeat["route"] != "native_donor"))
    print(json.dumps(rows, indent=2))
    assert all(row["passed"] for row in rows)
if __name__ == "__main__":
    main()
