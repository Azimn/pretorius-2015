"""Run the fixed CLI transcripts, historical controls, and adaptive cellar visit."""
import importlib.util
import json
from pathlib import Path
import sys

D = Path(__file__).resolve().parent
SOURCE = D.parent / "2026-12-16-vocative-recognition"
spec = importlib.util.spec_from_file_location("donor_replay", SOURCE / "run.py")
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
from pach_knock_report import KnockReportVisit
from pach_ordinary_proposal import VocativeVisit

out = Path(sys.argv[1])
out.mkdir(exist_ok=True)
def payload(row):
    return {k: v for k, v in row.items() if k != "mode"} | {
        "trace": {k: v for k, v in row["trace"].items() if k != "elapsed_ms"}}
before, after = [h.rows(out / f"{name}.jsonl") for name in ("before", "after")]
assert len(before) == len(after) == 24
delta = []
for a, b in zip(before, after):
    assert (a["visitor"], a["input"], a["turn"]) == (b["visitor"], b["input"], b["turn"])
    assert a["trace"]["calls"] == b["trace"]["calls"] == 0
    if payload(a) == payload(b):
        continue
    if (b["visitor"], b["turn"]) == ("expiry", 3):
        assert payload(a)["trace"] == payload(b)["trace"]
        assert b["trace"]["route"] == "repair" and "report" not in b["trace"]
        continue
    assert a["trace"]["route"] == "repair"
    assert b["trace"]["route"] in {"sensory_inquiry", "sensory_followthrough"}
    assert b["trace"]["cause_confirmed"] is False
    assert b["trace"]["report"]["source"] == "visitor_report"
    delta.append((b["visitor"], b["turn"]))
assert delta == [("passage",i) for i in range(1,5)] + [
    ("landing",i) for i in range(1,4)] + [("expiry",1)]
repair = lambda rows: sum(r["trace"]["route"] == "repair" for r in rows)
print(f"Fixed real CLI: {len(before)} matched turns; repair {repair(before)} -> {repair(after)}; "
      f"{len(delta)} improved routes. No model calls, cause confirmations, or false activations; the post-expiry repair wording changed.")
prior = h.source_cases(SOURCE / "legacy-after.jsonl.gz")
old, new = (h.execute(cls, prior) for cls in (VocativeVisit, KnockReportVisit))
assert len(old) == 360 and old == new
print("Historical control: 360 matched replies/non-timing traces unchanged.")
fresh = json.loads((SOURCE / "fresh.json").read_text())
for n, cls in (("before", VocativeVisit), ("after", KnockReportVisit)):
    rows = h.execute(cls, fresh, adaptive=True)
    h.save(out, f"adaptive-{n}.jsonl", rows)
    cellar = [r for r in rows if r["visitor"] == "cellar visitor"]
    print(f"Response-conditioned cellar: {n}, repair {repair(cellar)}/{len(cellar)}")
