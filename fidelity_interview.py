"""Collect a non-training interview on an isolated snapshot. No automatic fidelity score."""
import argparse
import json
import sqlite3
from pathlib import Path
from pretorius import Doctor

CASES=Path(__file__).parent/"evaluation"/"fidelity_cases.json"

def interview(path=None, seed=2015):
    cases=json.loads(CASES.read_text(encoding="utf-8"))
    # Fresh copy per question avoids carryover and ensures source DB is unchanged.
    for case in cases:
        d=Doctor(":memory:",seed=seed,learn=False)
        try:
            if path:
                with sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True) as source:
                    source.backup(d.db)
                # Constructor's schema must be restored for older snapshots.
                d.language.__init__(d)
                d.discourse.__init__(d)
                d.style.__init__(d)
                d.temperament.__init__(d)
            d.style.seal()
            reply=d.respond(case["prompt"],speaker="Fidelity interviewer",origin="evaluation")
            yield {"id":case["id"],"prompt":case["prompt"],"reply":reply}
        finally:
            d.close()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",type=Path)
    p.add_argument("--output",type=Path)
    p.add_argument("--seed",type=int,default=2015)
    a=p.parse_args()
    if a.db and not a.db.is_file(): p.error("Database does not exist.")
    result="".join(json.dumps(x,ensure_ascii=False)+"\n" for x in interview(a.db,a.seed))
    if a.output: a.output.write_text(result,encoding="utf-8")
    else: print(result,end="")
if __name__=="__main__": main()
