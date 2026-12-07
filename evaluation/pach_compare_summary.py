"""Summarize mechanical runtime measures only; do not infer dialogue quality."""
import json
from pathlib import Path
from statistics import mean, median
import sys

def summarize(path):
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    calls = [r for r in rows if r["trace"]["calls"]]
    errors = sum(any(x.startswith("model_error:") for x in r["trace"]["rejected"]) for r in rows)
    routes = {}
    for r in rows:
        route = r["trace"]["route"]
        routes[route] = routes.get(route, 0) + 1
    return {"turns": len(rows), "model_calls": sum(r["trace"]["calls"] for r in rows),
            "model_error_turns": errors, "routes": routes,
            "mean_ms": round(mean(r["trace"]["elapsed_ms"] for r in rows), 2) if rows else None,
            "median_model_turn_ms": round(median(r["trace"]["elapsed_ms"] for r in calls), 2) if calls else None}

if __name__ == "__main__":
    print(json.dumps({p.stem: summarize(p) for p in sorted(Path(sys.argv[1]).glob("*.jsonl"))}, indent=2))
