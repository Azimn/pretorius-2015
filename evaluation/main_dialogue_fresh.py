"""Fresh response-conditioned comparison; automated visitor, not human review."""
import json
from pathlib import Path
import sys
from collections import Counter
from time import perf_counter
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evaluation.pach_adaptive import Visitor, REPAIR
from evaluation.pach_ordinary_compare import run
from pach_integrated import IntegratedVisit, OFFLINE
from pach_opinions500 import OpinionBankVisit, OPINIONS500, VersatileOpinionVisit, VERSATILE

def main():
    root=Path("dialogue-results")
    root.mkdir()
    d=json.loads(Path("evaluation/main_dialogue_fresh.json").read_text(encoding="utf-8"))
    cards={c["key"]:c for c in d["cards"]}
    summary=[]
    for mode, factory in [(OPINIONS500,OpinionBankVisit),(VERSATILE,VersatileOpinionVisit)]:
        for cohort in (1,2):
            profiles=[(p["key"], Visitor(p,cards)) for p in d["visitors"] if p["cohort"]==cohort]
            output=root/f"{mode}-{cohort}.jsonl"
            start=perf_counter()
            run(profiles,factory,output,True)
            elapsed=perf_counter()-start
            rows=[json.loads(s) for s in output.read_text(encoding="utf-8").splitlines()]
            assert len(rows)==120
            routes=Counter(x["trace"].get("route","unspecified") for x in rows)
            repeated=sum(a["visitor"]==b["visitor"] and a["reply"]==b["reply"] for a,b in zip(rows,rows[1:]))
            stats=dict(mode=mode,cohort=cohort,turns=len(rows),calls=sum(x["trace"]["calls"] for x in rows),repair_regex=sum(bool(REPAIR.search(x["reply"])) for x in rows),adjacent_exact_repeats=repeated,routes=dict(routes),elapsed_seconds=elapsed)
            summary.append(stats)
            print("SUMMARY "+json.dumps(stats),flush=True)
            for x in rows:
                print("TURN "+json.dumps({k:x[k] for k in ("visitor","turn","input","reply","visitor_decision")},ensure_ascii=True),flush=True)
    (root/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
if __name__=="__main__":
    main()
