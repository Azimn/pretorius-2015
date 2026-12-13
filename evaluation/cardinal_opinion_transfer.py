"""Paired fixed probes of the actual native offline visit. Not a fresh interview."""
import json
from pach import Individual
from pach_unified import RecollectionVisit

CASES = (
    ("bare_challenge", ("What do you think of mistaking precision for accuracy?", "I disagree.", "I disagree.", "May I open the window?")),
    ("reason", ("What do you think of using the same apparatus twice?", "I disagree because repetition is evidence.", "Why?", "Please drop the subject.", "Why?")),
    ("unrecognized_reason", ("What do you think of using the same apparatus twice?", "I disagree because my shoes are uncomfortable.")),
    ("reported_reason", ("What do you think of using the same apparatus twice?", "She said, 'I disagree because repetition is evidence.'")),
    ("independent_topic", ("Do you enjoy music?", "What do you think of a command phrased as a question?", "I disagree.", "May I open the window?", "Why?")),
)
for name, turns in CASES:
    visit = RecollectionVisit(Individual(), "cardinal-opinion-test")
    for n, text in enumerate(turns, 1):
        reply, trace = visit.turn(text)
        assert trace["calls"] == 0
        print(json.dumps(dict(case=name, turn=n, visitor=text, reply=reply, trace=trace), default=str), flush=True)
