# Inspection follow-through (2026-12-28 UTC)

Research-only opt-in candidate. Parent: 722d988d61d2e096307ebf00fbf068703d7ca557.
The previous seam could ask about what a visitor examined but failed to consume
their actual answer. The new mode binds to the exact delivered question and
the same visitor's next turn, distinguishes a result, counterresult, unavailable
result and document report, and retains uncertainty rather than claiming it
independently examined anything. Six topic-specific adjudications. No world
mutation, durable opinion changes, external tools or model calls.

## Evidence
Frozen 72-case corpus (sha256 in freeze.sha256); 732 turns per arm. Generic
repairs 78 to 48; 30 replaced: 12 reported findings, 5 document findings,
6 counterfindings, 6 unresolved, 1 incomplete document. 696 complete traces
unchanged excluding elapsed time and mode, six trailing repeat traces altered
by reply history while still repairing. Author-aware transfer: 300 turns per
arm, repairs 30 to 17, 13 of 18 intended variants handled, five still missed;
287 traces unchanged. Adaptive six-visitor script conditionally responds to
the delivered route: 66 turns each, repairs 12 to 6, six improved actual
replies, 54 exact traces. All arms used zero model calls. Regression replay:
14,351 earlier turns unchanged (elapsed time excluded); one non-dictionary
historical probe format deliberately skipped, listed in regression.json.
593 unittest tests passed. This is bounded dialogue coverage, not general
language understanding, human validation, native MINIMUS integration or a
demonstration of autobiographical cognition.

Examples from actual adaptive run:
* "The apparatus could register only one result." -> "If it could show only
  one result, I should call it a demonstration, not a fair experiment."
* "I could not determine whether the vessel was sound." -> "Then the
  apprentice's share in the accident remains an open question."
* "He retained his lodging after the refusal." -> "Kept his lodging, did
  he? That removes one alleged consequence, not necessarily the possibility
  of pressure."

Next exposed seam: all six adaptive conversations still repair when asked
whether the finding alters the Doctor's opinion or when the visitor agrees
to leave the question open. Test bounded conditional judgment or closure
without treating visitor testimony as verified or changing durable opinions.

## Donor and period constraints
[ChatScript Advanced User Manual](https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Advanced-User-Manual.md)
describes rejoinders tied to prior output and topic state; the reusable
principle here is output-dependent admission plus expiration rather than
unrestricted topic matching. [Colby et al. (1971)](https://courses.cs.umbc.edu/471/papers/colby_71.pdf)
illustrates context-sensitive return to a topic; no psychopathology or authored
text imported. [Mill, A System of Logic (1843)](https://www.gutenberg.org/ebooks/27942)
is a period-relevant reference for separating evidence and inference, not
proof of the character's own opinions. All candidate wording is original
inferred characterization, not film dialogue; no audiovisual or live-human
review conducted.

## Reproduction
Run from the repository root with Python 3:
```sh
D=evaluation/evidence/2026-12-28-inspection-followup
sha256sum -c "$D/freeze.sha256"
python -m unittest discover
python evaluation/pach_visit.py --mode hybrid-integrated-evidence-detail-offline --cases "$D/cases.json" --output "$D/baseline.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-inspection-followup-offline --cases "$D/cases.json" --output "$D/candidate.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-evidence-detail-offline --cases "$D/transfer.json" --output "$D/transfer-baseline.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-inspection-followup-offline --cases "$D/transfer.json" --output "$D/transfer-candidate.jsonl"
python "$D/adaptive.py" baseline > "$D/adaptive-baseline.jsonl"
python "$D/adaptive.py" candidate > "$D/adaptive-candidate.jsonl"
python "$D/compare.py"
python "$D/replay_controls.py"
```
Raw transcript archive: concatenate ordered transcripts.zip.part-* into
transcripts.zip and unzip in the evidence directory, then verify raw.sha256
from that directory. Reproduction outputs must be written to new files if
the originals are already extracted.
