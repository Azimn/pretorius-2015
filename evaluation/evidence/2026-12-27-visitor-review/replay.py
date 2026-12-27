"""Replay the frozen evaluator inputs against the current default runtime."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from pach import Individual
from pach_unified import RecollectionVisit

def replay():
    path = Path(__file__).with_name("before.jsonl")
    scene = None
    for line in path.read_text(encoding="utf-8").splitlines():
        source = json.loads(line)
        if scene != source["scene"]:
            scene = source["scene"]
            visit = RecollectionVisit(Individual(), scene)
        q = source["input"]
        reply, trace = visit.turn(q)
        assert visit.history[-1] == (q, reply) and trace["calls"] == 0
        yield dict(source, reply=reply, route=trace["route"], calls=trace["calls"])

if __name__ == "__main__":
    for row in replay():
        print(json.dumps(row, ensure_ascii=False))
