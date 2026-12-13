"""Pilot 20: compare existing current-turn and context alternatives after closure veto.
Fixed development replay, not fresh conversation. No new response bank.
"""
import json
from closure_veto_pilot19 import select, CASES
from boundary_gate_pilot03 import Experiment

def choose(visitor, arms, recent):
    baseline = select(visitor, arms["learned_context"], recent)
    if baseline["route"] != "closure_veto":
        return baseline
    # Only accept an independently supported non-boundary alternative.
    # Agreement is a hypothesis, not proof of semantic relevance.
    current = arms["learned_current"]
    lexical = arms["lexical_current"]
    if current["label"] != lexical["label"]:
        return baseline
    if current["label"] in {"depart", "decline"} or current["reply"] in recent:
        return baseline
    alternative = select(visitor, current, recent)
    if alternative["route"] == "learned":
        return dict(alternative, route="agreed_current_alternative")
    return baseline

def main():
    model = Experiment(2)
    cases = CASES + [
        ("I have started collecting fossils.", "open"),
        ("My colleague says she must leave.", "open"),
        ("I am staying for another hour.", "open"),
        ("I shall leave you to your work.", "depart"),
        ("Please stop asking me questions.", "decline"),
    ]
    for visitor, expected in cases:
        arms = model.predict("", visitor)
        before = select(visitor, arms["learned_context"], ())
        after = choose(visitor, arms, ())
        if expected == "open":
            assert after["label"] not in {"depart", "decline"}
        else:
            assert after == before and after["label"] == expected
        print(json.dumps(dict(visitor=visitor, expected=expected, before=before,
                              after=after, arms=arms)), flush=True)
    # Same callback under both actual preceding replies.
    first = CASES[0][0]
    arms = model.predict("", first)
    for mode, initial in [("before", select(first, arms["learned_context"], ())),
                          ("after", choose(first, arms, ()))]:
        visitor = "Mostly beetles."
        arms2 = model.predict(initial["reply"], visitor)
        result = (select(visitor, arms2["learned_context"], (initial["reply"],))
                  if mode == "before" else choose(visitor, arms2, (initial["reply"],)))
        print(json.dumps(dict(mode=mode, previous=initial, visitor=visitor, result=result)), flush=True)
        assert result["label"] not in {"depart", "decline"}

if __name__ == "__main__":
    main()
