"""Post-implementation author-aware transfer probes. Not a blind test."""
import json
from pathlib import Path
import sys
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from evaluation.pach_ordinary_compare import run
from pach_opinions500 import OpinionBankVisit, VersatileOpinionVisit, OPINIONS500, VERSATILE
from evaluation.pach_adaptive import REPAIR

def main():
    data=json.loads(Path("evaluation/versatile_transfer.json").read_text(encoding="utf-8"))
    root=Path("dialogue-results")
    root.mkdir(exist_ok=True)
    for mode, cls in ((OPINIONS500,OpinionBankVisit),(VERSATILE,VersatileOpinionVisit)):
        output=root/("transfer-"+mode+".jsonl")
        run(data.items(),cls,output)
        rows=[json.loads(s) for s in output.read_text(encoding="utf-8").splitlines()]
        print("TRANSFER_SUMMARY "+json.dumps(dict(mode=mode,turns=len(rows),calls=sum(r["trace"]["calls"] for r in rows),repairs=sum(bool(REPAIR.search(r["reply"])) for r in rows),routes=dict(Counter(r["trace"].get("route") for r in rows)))),flush=True)
        for row in rows:
            print("TRANSFER_TURN "+json.dumps(dict(mode=mode,**row),ensure_ascii=True),flush=True)
if __name__=="__main__":
    main()
