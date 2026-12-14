"""Fixed development probes, not fresh interviews or training.
Parent fbac7aee65feae3a9c55f3218035d096b70d2865.
Observed defect from prior paired report: reported disagreement receives
"Which part do you want my opinion on?" despite correct ownership.
Donor reference: Cardinal complaint and acknowledgment generators, original
a43f0cf3cc21c406a4acd60428d53c44c15f5947, conversion septimus-conversion.
No donor code copied. Run from repo root:
python -m evaluation.cardinal_reported_speech_probe
Review replies manually for substantive reaction and speaker ownership.
"""
import json
from pach import Individual
from pach_unified import RecollectionVisit

TOPIC = "What do you think of using the same apparatus twice?"
CASES = {
    "reported": (TOPIC, "She said, 'I disagree because repetition is evidence.'", "What do you make of her argument?", "May I open the window?", "Why?"),
    "indirect": (TOPIC, "My colleague thinks repeated readings prove the instrument is sound.", "Would you agree with him?"),
    "direct_control": (TOPIC, "I disagree because repetition is evidence.", "Why?"),
    "negated_control": (TOPIC, "She never said repetition was evidence.", "May I open the window?"),
    "unrelated_control": (TOPIC, "My colleague said the train was late.", "Why?"),
    "release_control": (TOPIC, "Please drop the subject.", "She said repetition was evidence."),
    "correction": (TOPIC, "I disagree because repetition is evidence.", "No, that was her argument, not mine.", "What do you think of it?"),
}

def main():
    for name, turns in CASES.items():
        visit = RecollectionVisit(Individual(), "reported-speech-probe")
        for n, text in enumerate(turns, 1):
            before = len(visit.history)
            reply, trace = visit.turn(text)
            assert trace["calls"] == 0
            assert len(visit.history) == before + 1
            assert visit.history[-1] == (text, reply)
            print(json.dumps(dict(case=name, turn=n, visitor=text,
                                  reply=reply, trace=trace,
                                  bank_topic=getattr(visit, "bank_topic", None)),
                             default=str), flush=True)

if __name__ == "__main__":
    main()
