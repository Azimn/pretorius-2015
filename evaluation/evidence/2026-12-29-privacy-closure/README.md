# Bounded privacy closure after quiet company

Scheduled Dec 29, 2026, 01:10 CT. Parent ef440c09642bc2bbae56e0ffb62dd9ed7c1933ee. Opt-in offline Python Expression donor; no production or MINIMUS change.

The previous adaptive visits showed the Doctor welcoming a tired visitor, then needlessly interrogating them after a distinct privacy request. This increment uses the existing context-specific rejoinder mechanism (see previous cycle's [Wilcox Suzette donor](https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md)). It adds no psychological state, medical interpretation, new historical fact, or claim of film fidelity.

The actor-bound immediately preceding delivered quiet-company decline authorizes one distinct explicit privacy move, then at most one adjacent explicit inability/refusal to elaborate. Exact repetition, unrelated requests, quotes, questions, compound statements, mismatched actor and stale receipt cannot take the new route. Substantive parent routes always prevail. Each receipt is consumed on the next turn whether matched or not. Two original terse replies only. The independent donor seam is `privacy_move(raw, stage)` and `PrivacyClosureVisit`; a native port must bind the receipt to actual acknowledged delivery, not merely generated words. No external action or durable attitude is asserted.

## Executed evidence

Frozen matched CLI 11 visits, 42 turns per arm: 7 generic repair routes replaced, 34 normalized rows identical, one unrelated later generic repair rotation changed after a topic pivot (no stale privacy receipt). All quote, compound, duplicate, question, unbound, uncertainty-only and expiry controls preserved. New topic and reason remain answerable.

Fresh author-aware response-contingent five visits, 30 turns per arm: four distinct opening/decline/privacy/final closure sequences worked; one opener outside the existing grammar still failed. Generic repair routes 12 to 4. New discourse inputs follow response quality, not matched human judgments.

Reused broad adaptive cohorts: 109 to 99 generic repair-pattern matches in 240 turns, 226 normalized rows identical, zero meta-pattern matches and model calls in both arms. Five new privacy replies caused five subsequent visitor courtesy acknowledgements to receive the existing courteous response instead of interrogation. Later music-teacher tea sequence still fails; its inputs and generic repair order shifted. Neither these counts nor the two recovered courtesy endings establish broad responsiveness or character fidelity.

## Reproduction

```sh
p=evaluation/evidence/2026-12-29-privacy-closure
(cd "$p"; sha256sum -c freeze.sha256)
python evaluation/pach_visit.py --mode hybrid-integrated-quiet-company-offline --cases "$p/cases.json" --output "$p/before.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-privacy-closure-offline --cases "$p/cases.json" --output "$p/after.jsonl"
python "$p/fresh.py" > "$p/fresh.jsonl"
python "$p/broad.py"
python "$p/replay_controls.py"
python -m unittest discover
```

Archived actual CLI and adaptive traces are xz compressed. No independent human or film rating, no native integration, no release qualification. Next: investigate the actual tea/cup sensory distinction with matched evidence and no ungrounded sensory assertion; examine whether existing preference/evidence distinction already has a reusable route.

Full unit regression: 690 tests passed in 109.144 seconds. Historical replay: 139,225 normalized compatible earlier turns identical; one structured referent probe excluded.
