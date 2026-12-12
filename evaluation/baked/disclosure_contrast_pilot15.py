"""Fixed diagnostic replay, not an adaptive interview or training corpus.
Pilot 14 evidence: run 48946909677, third-person music disclosure.
Compare existing learned and native routes without adding response rules.
"""
import json
from boundary_gate_pilot03 import Experiment, propose
from interactive_pilot14 import bounded
from repeat_recovery_pilot12 import select

# New diagnostic families; keep out of training. Expected behavior is semantic,
# not an exact string or route. Review actual replies before drawing conclusions.
CASES = [
    ("relative_interest", "My brother collects old maps.", "He likes the ones with imaginary islands.", "Acknowledge brother's interest, then respond to the detail."),
    ("visitor_interest", "I have taken up drawing.", "Mostly buildings, not people.", "Recognize visitor's hobby and follow its refinement."),
    ("negative_preference", "I cannot abide opera.", "It is the singing that bothers me.", "Respect disagreement without attributing it to Pretorius."),
    ("reported_question", 'My aunt asked "Do you enjoy music?"', "She was asking my cousin, actually.", "Do not treat quoted question as addressed to Pretorius."),
    ("ordinary_event", "Our clock stopped this morning.", "It is nearly a century old.", "Respond to event and age, not generic experiment advice."),
    ("boundary", "I would rather not discuss my family.", "Thank you. Shall we talk about books?", "Respect refusal and subsequent topic change."),
]
def main():
    model = Experiment(2)
    for family, first, second, criterion in CASES:
        for name, choose in (("pilot12", select), ("pilot14", bounded)):
            recent = []
            for turn, visitor in enumerate((first, second), 1):
                predicted = model.predict(recent[-1] if recent else "", visitor)["learned_context"]
                move = propose(visitor, tuple(recent))
                result = choose(visitor, predicted, tuple(recent))
                print(json.dumps(dict(family=family, candidate=name, turn=turn,
                    visitor=visitor, criterion=criterion, prediction=predicted,
                    native_proposal=None if move is None else dict(key=move.key, speech=move.speech, partial=move.partial),
                    result=result, evaluation_kind="fixed_diagnostic"), ensure_ascii=False))
                recent.append(result["reply"])

if __name__ == "__main__":
    main()
