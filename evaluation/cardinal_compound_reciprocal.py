"""Fixed response-conditioned compound reciprocity regression, not training."""
import json
from pach import Individual
from pach_unified import RecollectionVisit

def main():
    for disclosure in ("I prefer historical novels. What about you?",
                       "I enjoy detective fiction. And you?",
                       "He prefers historical novels. And you?",
                       "I prefer opera. And you?"):
        v = RecollectionVisit(Individual(), "compound-reciprocity")
        def turn(text):
            reply, trace = v.turn(text)
            assert trace["calls"] == 0 and v.history[-1] == (text, reply)
            print(json.dumps(dict(case=disclosure, visitor=text, reply=reply, trace=trace), default=str), flush=True)
            return reply
        for opening in ("What does a cloud taste like?", "What is the price of moonlight?", "What colour is silence?"):
            if turn(opening).lower().endswith("do you read much?"):
                turn(disclosure)
                turn("Why?")
                break

if __name__ == "__main__":
    main()
