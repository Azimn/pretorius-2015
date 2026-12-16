"""Offline interactive evaluation, not a scripted benchmark.
Run from repository root: python evaluation/interactive_visit.py --output visit.jsonl
Choose each next visitor utterance only after reading the actual reply.
"""
import argparse
import json
import sys
from pathlib import Path
from collections import Counter

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from pach import Individual
    from pach_unified import RecollectionVisit
    visit = RecollectionVisit(Individual(), "visitor")
    routes = Counter()
    calls = turns = streak = longest = 0
    with open(args.output, "x", encoding="utf-8") as out:
        while True:
            try:
                raw = input("Visitor: ")
            except (EOFError, KeyboardInterrupt):
                break
            if raw == "/quit":
                break
            if not raw.strip():
                continue
            reply, trace = visit.turn(raw)
            turns += 1
            route = trace["route"]
            calls += trace["calls"]
            routes[route] += 1
            streak = streak + 1 if route == "repair" else 0
            longest = max(longest, streak)
            out.write(json.dumps(dict(turn=turns, visitor=raw, reply=reply, trace=trace), ensure_ascii=False) + "\n")
            out.flush()
            print("Pretorius:", reply, flush=True)
            if trace["calls"]:
                raise RuntimeError("Offline qualification violated; trace saved")
    print(json.dumps(dict(turns=turns, routes=routes, calls=calls, longest_route_repair_streak=longest)))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
