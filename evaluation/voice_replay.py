"""Run this file with the checkout to evaluate as its argument."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from pach import Individual
from pach_unified import RecollectionVisit

scenes = [
    ["Do you enjoy painting?", "What do you like about it?", "Tell me more.",
     "What went wrong?", "Was he right?"],
    ["Do you enjoy drawing?", "Why?", "I draw too."],
    ["Can you draw?", "Tell me more.", "What else?", "Was he right?"],
    ["No more questions tonight.", "What is life?", "Do you enjoy painting?",
     "I paint too.", "I prefer oils."],
    ["Do you enjoy painting?", "Never mind.", "What went wrong?"],
]
results = []
for scene in scenes:
    visit = RecollectionVisit(Individual(), "Guest")
    rows = []
    for raw in scene:
        reply, trace = visit.turn(raw)
        assert visit.history[-1] == (raw, reply) and trace["calls"] == 0
        rows.append([raw, reply, trace["route"]])
    results.append(rows)
print(json.dumps(results, indent=2))
