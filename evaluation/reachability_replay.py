"""Frozen development dialogues. Run with the path to a checkout."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from pach import Individual
from pach_unified import RecollectionVisit
cases = {
    "painting": ["Would you take pleasure in painting?", "What makes you say that?",
                 "Could you elaborate a little?", "What was the trouble?", "Did he have a point?"],
    "drawing": ["Do you enjoy drawing?", "What is it about drawing that appeals to you?",
                "I do some drawing myself."],
    "opinion": ["Can we discuss repaired clocks?", "What makes you think that?",
                "Could you explain a little further?"],
    "ability": ["Can you draw?", "Why?", "Have you ever tried painting?"],
    "no_referent": ["Do you enjoy painting?", "Was the artist right?"],
    "switch": ["Do you enjoy painting?", "Can we talk about photographs and framing?",
               "Did he have a point?"],
    "release": ["Do you enjoy painting?", "Never mind.", "What makes you say that?"],
    "quoted": ["Do you enjoy painting?", 'She asked, "What makes you say that?"'],
    "compound": ["Do you enjoy painting?", "What makes you say that? Where is Paris?"],
    "unrelated": ["Do you enjoy painting?", "What makes you think Henry is dishonest?"],
    "privacy": ["Do you enjoy painting?", "Who was Theodor?", "What makes you say that?"],
}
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
