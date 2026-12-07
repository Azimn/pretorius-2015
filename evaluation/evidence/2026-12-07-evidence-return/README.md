# Explicitly returning to an interrupted observation

Baseline: `f67a0b76d75de476898f80b91abac734a8c7dee3`, the frozen Dot
opinion-bank control. This change preserves that launcher. Enable the candidate
with `--mode hybrid-integrated-evidence-return-offline` in `evaluation/pach_visit.py`.

A practical interruption is not always a change of subject. The baseline answers
the request to put down a valise, then loses the report about a pointer. The
candidate retains one hidden bookmark when the old evidence route yields to a
recognized room request. Only an explicit return naming an exact reported object
can recover it on the next turn. Nothing returns on an ambiguous pronoun, quote,
different object, second detour, privacy request, or different visitor. The
original wording of turns is kept in public history. A trial and its outcome
cannot transfer to another object when the visitor returns to it by name.

> Visitor: Back to the brass pointer.
> Baseline: Which part do you want my opinion on?
> Candidate: You said the brass pointer shifted only when you turned the screw.
> Visitor: What would you try next?
> Candidate: I'd compare what the brass pointer does under each condition before explaining it.

## Evidence and reproduction

The 66 fixed inputs across 17 conversations were saved and run on the baseline
before implementing the bookmark. They are author-designed diagnostics, not
independent or adaptive qualification. The author re-read the changed replies:
15 misses became full responses, two became partial, and one remained a miss
with different filler. No claim is made about the relevance of unchanged fixed
turns. The two partial turns expose an inherited next-step wording issue: the
route says “Neither account” even when only one negative observation remains.
Natural returns without the exact object name are still unsupported.

The unchanged 120-turn dev suite and older 240-turn suites produced identical
visitor inputs, spoken replies, routes, and model-call counts across both arms;
the existing 55/120 broad result is not improved by this change. Both arms ran
with zero inference. All 259 tests passed, including eight new cases. There was
no independent human or film voice review. A four-turn smoke comparison layering
the mixin over `VersatileOpinionVisit` at parallel head `469520e108a664fbee7e76d999fc70f78a08ea10`
also reproduced the fix; this is not a merge or wider compatibility guarantee.

Commands from the repository root (choose a new output directory):

```sh
sha256sum -c evaluation/evidence/2026-12-07-evidence-return/probes.sha256
python -m unittest discover
python evaluation/evidence/2026-12-07-evidence-return/replay.py /tmp/pretorius-evidence-return
```

Archived JSONL files are gzip-compressed; use `gzip -dc` to inspect. Fixed
transcripts were collected through the public CLI and development suites through
the visitor runner. `changed-turn-relevance.csv` records the author-aware review.
