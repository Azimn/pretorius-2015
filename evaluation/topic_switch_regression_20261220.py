"""Executable paired regression for the observed painting entry failure.
Base: 5a0ada73cb7adb5709e697c33a7f334586f6010c.
Source: evaluation/evidence/2026-12-20-dot-clock-dialogue/conversations.py
and pach_public_thread.py OPEN_STORY, eligible, observe, propose.
ChatScript reference: https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Basic-User-Manual.md
Documentation only; no upstream code imported or upstream execution claimed.
Run from checkout: python evaluation/topic_switch_regression_20261220.py .
New authored probes, not live visits or independent ratings.
"""
import json
import sys
from pathlib import Path

def main():
    sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
    from pach import Individual
    from pach_unified import RecollectionVisit
    from pach_public_thread import PUBLIC
    prefix = ["Can we discuss repaired clocks?", "Do go on.",
              "Actually, let us leave clocks alone."]
    cases = [
        ("known_entry", prefix, "Have you ever tried painting?", True),
        ("observed_gap", prefix, "Do you enjoy painting?", True),
        ("variant", prefix, "Are you fond of painting?", True),
        ("fresh_entry", [], "Do you enjoy painting?", True),
        ("quoted", prefix, 'She asked, "Do you enjoy painting?"', False),
        ("third_person", prefix, "Does Henry enjoy painting?", False),
        ("negated", prefix, "I do not enjoy painting.", False),
        ("unrelated", prefix, "Do you enjoy repairing clocks?", False),
    ]
    results = []
    for name, opening, question, expected in cases:
        visit = RecollectionVisit(Individual(), "Guest")
        rows = []
        for raw in opening + [question, "Tell me more."]:
            reply, trace = visit.turn(raw)
            assert visit.history[-1] == (raw, reply)
            rows.append(dict(input=raw, reply=reply, trace=trace,
                             active=getattr(visit.public_thread, "key", None)))
        entry = rows[-2]
        actual = (entry["active"] == "painting" and
                  entry["reply"] in PUBLIC["painting"].opening)
        results.append(dict(case=name, expected=expected, actual=actual,
                            passed=actual == expected, rows=rows))
    print(json.dumps(results, indent=2, default=str))
    return int(not all(row["passed"] for row in results))

if __name__ == "__main__":
    raise SystemExit(main())
