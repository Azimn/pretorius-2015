"""Recover relevant answers on explicit repeated questions.
Pilot 11 evidence: run 48906302716, repeat_control.
Fixed replay, not an adaptive interview. No new dialogue.
"""
import json
from donor_relevance_pilot09 import select as baseline
from boundary_gate_pilot03 import gate, propose, Experiment

def select(visitor, predicted, recent):
    result = baseline(visitor, predicted, recent)
    if result["route"] != "learned" or not recent:
        return result
    # Only immediate repetition of a complete, independently recognized
    # question is eligible. Do not resurrect stale topics or partial proposals.
    if not visitor.rstrip().endswith("?"):
        return result
    move = propose(visitor, ())
    if move and not move.partial and move.speech == recent[-1]:
        return dict(label=move.key, reply=move.speech, route="native_clarification")
    return result

def main():
    model = Experiment(2)
    rows = []
    for first, second, expected in [
        ("Do you enjoy music?", "Do you enjoy music?", True),
        ("Do you enjoy paintings?", "Would you like paintings?", True),
        ("Do you enjoy music?", "My sister enjoys music.", False),
        ("Do you enjoy music?", "I do not enjoy music.", False),
        ("Do you enjoy music?", 'She asked "Do you enjoy music?"', False),
        ("Do you enjoy music?", "Do you enjoy music? What is my name?", False),
        ("Do you enjoy music?", "Please drop it.", False),
    ]:
        initial = baseline(first, model.predict("", first)["learned_context"], ())
        recent = (initial["reply"],)
        prediction = model.predict(initial["reply"], second)["learned_context"]
        before = baseline(second, prediction, recent)
        after = select(second, prediction, recent)
        rows.append(dict(first=first, initial=initial, visitor=second,
                         before=before, after=after, expected=expected,
                         passed=(after["route"] == "native_clarification") == expected))
    print(json.dumps(rows, indent=2))
    assert all(row["passed"] for row in rows)

if __name__ == "__main__":
    main()
