"""Read-only research check. Run with candidate root and a new output directory."""
import json
import subprocess
import sys
import time
from pathlib import Path


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def changes(root, now):
    head = git(root, "rev-parse", "HEAD")
    base = git(root, "rev-list", "--first-parent", "-1", "--before=@" + str(now-3600), head)
    if not base:
        return head, [], "no earlier baseline"
    files = git(root, "diff", "--name-only", "--diff-filter=AM", base, head).splitlines()
    code = [f for f in files if (f.endswith((".py", ".c", ".h")) or
            f.startswith("authored/") and f.endswith((".json", ".jsonl", ".tsv")))]
    return head, code, base


def probe(root, slot):
    sys.path.insert(0, str(root))
    from pach import Individual
    from pach_unified import RecollectionVisit
    rows = [json.loads(x) for f in sorted((root/"authored/unified/hourly").glob("*.jsonl"))
            for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    n = len(rows)
    if n < 2:
        raise ValueError("need two distinct topics")
    i = slot % n
    j = (i + 1 + slot // n % (n-1)) % n
    a, b = rows[i], rows[j]
    opening = a["triggers"][slot // (n*(n-1)) % len(a["triggers"])]
    follow = a["followup"]["visitor"]
    result = {}
    for label, prompts in [("same", [opening, follow]),
                           ("switch", [opening, b["triggers"][0], follow]),
                           ("cold", [follow])]:
        v = RecollectionVisit(Individual(), "Guest")
        result[label] = []
        for q in prompts:
            reply, trace = v.turn(q)
            result[label].append(dict(input=q, reply=reply, route=trace.get("route"),
                                      calls=trace.get("calls")))
    last = {k:v[-1]["reply"] for k,v in result.items()}
    return dict(case=a["id"], interruption=b["id"], turns=result,
                exact_reference=last["same"] == a["followup"]["reply"],
                same_as_cold=last["same"] == last["cold"],
                same_after_switch=last["same"] == last["switch"],
                repairs=sum(t["route"] == "repair" for v in result.values() for t in v))


if __name__ == "__main__":
    root, out = [Path(x).resolve() for x in sys.argv[1:]]
    out.mkdir(exist_ok=True)
    now = int(time.time())
    head, code, base = changes(root, now)
    data = dict(head=head, base=base, changed=code, epoch=now,
                experiment=probe(root, now//3600))
    (out/"conversation.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(json.dumps(data, indent=2))
    if any(t["calls"] != 0 or not t["reply"].strip()
           for v in data["experiment"]["turns"].values() for t in v):
        sys.exit("Empty speech or offline condition unverified")
    if not code:
        sys.exit("No net source, test or authored change in 60 minutes. Review saved experiment.")
