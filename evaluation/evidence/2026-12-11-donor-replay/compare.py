"""Align the published donor job logs with both actual Pretorius replays."""
import argparse
from collections import defaultdict
import json
from pathlib import Path


def log_rows(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        start = line.find('{"')
        if start < 0:
            continue
        try:
            row = json.loads(line[start:])
        except json.JSONDecodeError:
            continue
        if (isinstance(row.get("input"), str) and isinstance(row.get("reply"), str)
                and isinstance(row.get("turn"), int)):
            yield row


def summarize(rows, expected):
    observed = [(r["case"], r["turn"], r["input"]) for r in rows]
    if observed != expected:
        raise ValueError("input, case, or turn mismatch")
    by_case = defaultdict(list)
    for row in rows:
        by_case[row["case"]].append(row["reply"])
    return {
        "turns": len(rows),
        "within_visit_transitions": sum(len(lines)-1 for lines in by_case.values()),
        "adjacent_repeats": sum(
            a == b for lines in by_case.values() for a,b in zip(lines, lines[1:])),
        "any_earlier_exact_repeat": sum(
            reply in lines[:i] for lines in by_case.values() for i,reply in enumerate(lines)),
        "unique_across_visits": len({r["reply"] for r in rows}),
        "repair_routes": (sum(r["trace"]["route"] == "repair" for r in rows)
                           if all("trace" in r for r in rows) else None),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for label in ("harry", "pybot", "starspace", "daily", "main"):
        p.add_argument(label, type=Path)
    a = p.parse_args()
    cases = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
    expected = [(int(case.removeprefix("visit-")), i, q)
                for case, turns in cases.items() for i,q in enumerate(turns, 1)]
    arms = {"harry": list(log_rows(a.harry)), "pybot": list(log_rows(a.pybot))}
    for r in log_rows(a.starspace):
        if r["arm"] not in {"lexical-current", "lexical-history", "learned-current", "learned-history"}:
            raise ValueError("unexpected arm")
        arms.setdefault(r["arm"], []).append(r)
    if len(arms) != 6:
        raise ValueError("missing donor arm")
    for label in ("daily", "main"):
        rows = [json.loads(s) for s in getattr(a, label).read_text(encoding="utf-8").splitlines()]
        for r in rows:
            r["case"] = int(r["visitor"].removeprefix("visit-"))
            if r["trace"]["calls"] != 0:
                raise ValueError("expected zero model calls on Pretorius")
        arms[label] = rows
    print(json.dumps({name: summarize(rows, expected) for name,rows in arms.items()}, indent=2))


if __name__ == "__main__":
    main()
