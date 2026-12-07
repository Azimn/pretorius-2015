"""Make public receipts from local raw screen log without distributing donor replies."""
import csv
import hashlib
import json
from pathlib import Path
import sys

w=csv.writer(sys.stdout, lineterminator="\n")
w.writerow(("arm","visit","turn","input","reply_status","route","model_calls","reply_sha256"))
for path in sorted(Path(sys.argv[1]).glob("*.jsonl")):
    indices={}
    for line in path.read_text().splitlines():
        row=json.loads(line)
        visit=row.get("visit",row.get("visitor"))
        indices[visit]=indices.get(visit,0)+1
        reply=row["reply"]
        status=(row.get("error") or ("missing" if not reply else "explicit-no-match"
                if reply=="<NO MATCH>" else "unknown-token" if reply=="unknown"
                else "rendered"))
        t=row.get("trace",{})
        w.writerow((path.stem,visit,indices[visit],row["input"],status,
                    t.get("route",""),t.get("calls",0),hashlib.sha256(reply.encode()).hexdigest()))
