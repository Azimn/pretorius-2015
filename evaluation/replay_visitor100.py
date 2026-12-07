"""Replay the supplied visitor evidence ZIP against the authoritative offline runtime."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pach import Individual
from pach_unified import RecollectionVisit

EXPECTED = "1031aabe1e1cf80d1bd28e4d556d961250136b06ee34a8ab6f605c60831178b9"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence_zip", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with zipfile.ZipFile(args.evidence_zip) as archive:
        original = [json.loads(line) for line in archive.read("transcripts.jsonl").splitlines()]
        grades = {(r["id"], r["turn"]): r for r in map(json.loads, archive.read("grades.jsonl").splitlines())}
    digest = hashlib.sha256(json.dumps([(r["id"],r["turn"],r["input"]) for r in original],
                           ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
    if digest != EXPECTED or len(original) != 1000:
        raise ValueError("Not the exact December 7, 2026 frozen visitor corpus")
    visits = {}
    result = []
    with args.output.open("x", encoding="utf-8") as out:
        for b in original:
            if b["id"] not in visits:
                visits[b["id"]] = RecollectionVisit(Individual(), b["name"])
            v = visits[b["id"]]
            assert len(v.history) == b["turn"]-1
            reply, trace = v.turn(b["input"])
            assert trace["calls"] == 0 and len(v.history) == b["turn"]
            row = dict(id=b["id"], era=b["era"], turn=b["turn"], input=b["input"],
                       baseline_reply=b["reply"], baseline_route=b["trace"]["route"],
                       baseline_grade=grades[(b["id"],b["turn"])]["grade"], reply=reply, trace=trace)
            result.append(row)
            out.write(json.dumps(row,ensure_ascii=False)+"\n")
    assert len(visits) == 100
    for era in ("modern","victorian","all"):
        rows = [r for r in result if era == "all" or r["era"] == era]
        streaks = defaultdict(lambda:[0,0])
        for r in rows:
            streak = streaks[r["id"]]
            streak[0] = streak[0]+1 if r["trace"]["route"] == "repair" else 0
            streak[1] = max(streak)
        print(json.dumps(dict(era=era, turns=len(rows),
              original_repairs=sum(r["baseline_route"]=="repair" for r in rows),
              candidate_repairs=sum(r["trace"]["route"]=="repair" for r in rows),
              changed_replies=sum(r["reply"]!=r["baseline_reply"] for r in rows),
              all_repair=sum(s[1]==10 for s in streaks.values()),
              long_streaks=sum(s[1]>2 for s in streaks.values()),
              routes=dict(Counter(r["trace"]["route"] for r in rows)), calls=0)))
    print("Input SHA256:",digest)

if __name__ == "__main__":
    main()
