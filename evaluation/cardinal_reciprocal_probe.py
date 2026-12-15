"""Response-conditioned reciprocal-question probes, not a fresh interview.
Use actual runtime openings only; no fabricated history or model calls.
Run from the candidate or baseline checkout with PYTHONPATH set to that root.
"""
import json
from pach import Individual
from pach_unified import RecollectionVisit

OPENINGS = (
    ("What do you think of using the same apparatus twice?", "She never said repetition was evidence.", "Why?", "Why?"),
    ("What do you think of using the same apparatus twice?", "My colleague said the train was late.", "Why?", "Why?"),
    ("You choose.", "Something else, please.", "Something else, please."),
    ("What does a cloud taste like?", "What is the price of moonlight?", "What colour is silence?"),
)

def main():
    for case, opening in enumerate(OPENINGS):
        v = RecollectionVisit(Individual(), "reciprocal-probe")
        def turn(text):
            reply, trace = v.turn(text)
            assert trace["calls"] == 0 and v.history[-1] == (text, reply)
            print(json.dumps(dict(case=case, visitor=text, reply=reply, trace=trace), default=str), flush=True)
            return reply
        for text in opening:
            reply = turn(text)
            if reply.lower().endswith(("do you read much?", "what do you like to hear?")):
                turn("And you?")
                turn("Why?")
                break

if __name__ == "__main__":
    main()
