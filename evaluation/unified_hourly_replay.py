"""Author-aware paired replay of the six hourly batches. Not human ratings."""
import json
from pathlib import Path
from collections import Counter
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pach import Individual
from pach_opinions500 import OpinionBankVisit
from pach_unified import UnifiedConversationVisit

def main():
    bank = ROOT / "authored/unified/hourly"
    cases = [json.loads(line) for p in sorted(bank.glob("*.jsonl")) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
    dest = Path(sys.argv[1])
    counts = {}
    with dest.open("x", encoding="utf-8") as out:
        for label, factory in (("baseline", OpinionBankVisit), ("unified", UnifiedConversationVisit)):
            routes = Counter()
            calls = 0
            for q in cases:
                for n, opening in enumerate(q["triggers"]):
                    visit = factory(Individual(), "visitor")
                    for turn, prompt in enumerate((opening, q["followup"]["visitor"]), 1):
                        reply, trace = visit.turn(prompt)
                        calls += trace["calls"]
                        route = trace.get("route", "unknown")
                        routes[route] += 1
                        row = dict(build=label, packet=q["id"], variant=n+1, turn=turn, input=prompt, reply=reply, trace=trace)
                        out.write(json.dumps(row, ensure_ascii=False) + "\n")
            counts[label] = dict(turns=sum(routes.values()), routes=dict(routes), calls=calls)
            if calls:
                raise RuntimeError("offline candidate used a model")
    print(json.dumps(counts, sort_keys=True))

if __name__ == "__main__":
    main()
