"""Check hand-scored judgments against real transcripts and summarize counts.
Run: python score.py /path/to/archive-root
"""
import csv
from collections import Counter
import json
from pathlib import Path
import sys

root=Path(sys.argv[1])
scores=json.loads(Path(__file__).with_name("judgments.json").read_text())
writer=csv.writer(sys.stdout,lineterminator="\n")
writer.writerow(("arm","visitor","turn","relevance","route","calls"))
for kind,p in scores.items():
    parts=kind.split("_")
    arm=f"hybrid-integrated-{parts[-1]}-offline"
    if parts[0]=="fresh":
        source=root/"published"/f"adaptive-1-{arm}.jsonl"
    elif parts[0]=="fixed":
        source=root/"published"/f"fixed-{arm}.jsonl"
    elif parts[0]=="reused":
        source=root/"published-reused"/f"adaptive-{parts[1]}-{arm}.jsonl"
    elif kind=="live_habits":
        source=root/"live-habits.jsonl"
    else:
        source=root/"live-ordinary-matched-replay.jsonl"
    counts=Counter()
    seen=set()
    label={(v,t):n for k,n in (("full",2),("partial",1)) for v,turns in p[k].items() for t in turns}
    for line in source.open():
        r=json.loads(line)
        key=(r["visitor"],r["turn"])
        grade=label.get(key,0)
        seen.add(key)
        route=r["trace"]["route"]
        calls=r["trace"]["calls"]
        assert not calls
        assert grade==0 or route!="repair", (kind,key)
        counts[grade]+=1
        counts["repair"]+=route=="repair"
        writer.writerow((kind,*key,grade,route,calls))
    assert set(label)<=seen
    print(kind,dict(counts),file=sys.stderr)
