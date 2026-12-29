# Quiet company, ordinary fatigue, and an explicit decline

Scheduled Dec 29, 2026, 00:10 CT. Baseline 6444596e978854f72519876ded7730754a1d75ce. Opt-in Python Expression donor only; no production or MINIMUS change.

The previous broad cohort exposed five repetitions of a visitor tired of ordinary conversation. The Doctor had asked for a problem instead of allowing company without interrogation. The existing PACH ordinary/habits implementation already includes original rest lines and bounded social context. Reuse those rather than writing a new psychology. The conversation mechanism follows the previously reviewed [Wilcox Suzette design](https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md): discriminate complete utterances by context and choose an appropriate rejoinder, not a wildcard. No new film claim or historical fact.

`QuietCompanyVisit` wraps the prior offline candidate. Only an otherwise generic repair can be superseded by the standalone quiet-company grammar. A decline is recognized only after an opening actually delivered to that actor on the immediately preceding turn. It consumes the receipt. No medical diagnosis, asserted action, inferred durable mood or commitment. The old rest lines are reused, with a bounded decline acknowledgement. The route remains optional, zero model calls.

## Actual experiment

Frozen before baseline CLI: 30 visits, 110 turns per arm. Twelve opening/decline pairs replaced 24 repairs, and four additional opening-only expiry controls replaced four repairs. Four subsequent expiry rows remained generic repairs with different rotation; 78 normalized rows identical. All 14 negative visits unchanged, including quoted, medical, compound and ambiguous requests. New scientific topic and reason were preserved in all 12 complete positive visits. Unscoped declines are deliberately left to existing behavior; failure on medical controls is not medical competence.

Fresh author-aware response-contingent probe: eight visits, 32 turns per arm. Five new compositional openers and their next declines worked; three more natural paraphrases still failed (e.g. "I'm all talked out after the journey."). Baseline 16 generic-repair routes, candidate six. The prompts diverge after the first response; this is not a matched clinical or human evaluation.

Broad previously used two 120-turn adaptive visitor cohorts: baseline 117 repair-pattern matches, candidate 109, both zero meta-pattern matches and model calls. 220/240 complete normalized rows identical. This includes two formerly successful courtesy endings that now became unresolved repairs after the visit policy chose a different follow-up path; subsequent unrelated repair rotation also changed. Do not equate the reduction with validated conversation quality. Real gaps remain after the first closure; repeated privacy requests should not elicit fresh interrogation. No independent film or human evaluation, and no release qualification.

## Reproduce

```sh
p=evaluation/evidence/2026-12-29-quiet-company
(cd "$p"; sha256sum -c freeze.sha256)
python evaluation/pach_visit.py --mode hybrid-integrated-objection-transfer-offline --cases "$p/cases.json" --output "$p/before.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-quiet-company-offline --cases "$p/cases.json" --output "$p/after.jsonl"
python "$p/compare.py"
python "$p/fresh.py"
python "$p/broad.py"
python "$p/replay_controls.py"
python -m unittest discover
```

Published transcripts are compressed with xz. Restore with xz -dk. The compare normalizes only elapsed time and mode. For the MINIMUS donor, `quiet_opening(raw)` and `quiet_decline(raw)` are standalone predicates; qualify after parent routing and bind a one-turn receipt to the actual delivered opening, actor and turn. Do not infer a diagnosis, visitor mood or consent from the predicate. This is an opt-in donor; no C99 parity is claimed.

Next: investigate repeated explicit privacy and closure after social opening using fresh visitor traces, not blind generic ACK matching. Preserve speaker control and the ability to change subject.

Full unit regression: 687 tests passed in 147.528 seconds. Five focused unit tests covered composition, one-use closure, actor/turn custody, adverse utterances and repetition.

Historical replay: all 139,115 compatible earlier string-input turns re-executed in both modes. Every normalized trace and reply remained identical. One structured referent probe was excluded and listed in historical.json.
