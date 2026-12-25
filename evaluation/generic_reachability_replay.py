"""Frozen cross-subject replay. Pass the checkout path to compare revisions."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from pach import Individual
from pach_unified import RecollectionVisit

cases = {label: [f"Could we talk about {label}?", "Could you expand on that?",
                 "Could you go into a little more detail?"]
         for label in ("glassware", "letters", "architecture", "railway stations",
                       "pencils", "insects", "collecting", "religious art", "handwriting", "gardening")}
cases.update({
    "named_opinion": ["Could we talk about negative results?", "Could you expand on that?"],
    "opinion": ["Can we discuss repaired clocks?", "What makes you think that?", "Could you expand on that?"],
    "switch": ["Do you enjoy painting?", "Could we talk about glassware?", "Could you expand on that?"],
    "no_more_questions": ["Do you enjoy painting?", "No more questions tonight.", "Could you expand on that?"],
    "graph": ["Can we talk about photographs and framing?", "Which part do you mean?", "I mean what the frame leaves out."],
    "release": ["Do you enjoy painting?", "Never mind.", "Could you expand on that?"],
    "compound": ["Do you enjoy painting?", "Could you expand on that? Where is Paris?"],
    "quotation": ["Do you enjoy painting?", 'She asked, "Could you expand on that?"'],
    "private": ["Could we talk about Theodor?", "Could you expand on that?"],
    "unknown": ["Could we talk about interplanetary taxis?", "Could you expand on that?"],
    "stale": ["Do you enjoy painting?", "Where is Paris?", "Could you expand on that?"],
})
results = {}
for name, inputs in cases.items():
    v = RecollectionVisit(Individual(), "Guest")
    rows = []
    for raw in inputs:
        reply, trace = v.turn(raw)
        assert v.history[-1] == (raw, reply)
        rows.append(dict(input=raw, reply=reply, route=trace["route"],
                         retrieved=trace.get("retrieved"), calls=trace["calls"]))
    results[name] = rows
print(json.dumps(results, indent=2))
