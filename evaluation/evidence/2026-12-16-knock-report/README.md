# Single-knock reports: opt-in Expression donor, December 16, 2026

Baseline: `aa5d209340c1735ec2322f5d21aa2b5471363dfe`. Added only an opt-in visit class/mode. After the existing repair, attribution, compound and quote guards, a bounded first-person “I heard a knock” report can start the existing sensory conversation. The input is preserved and the source is the visitor, never Pretorius or the world. Adjacent hypotheses remain conjecture; after a detour the report cannot justify an unsourced causal reply. No new factual claims or borrowed dialogue. This extends the [Wilcox-style bounded responder and rejoinder](../../WILCOX_SOURCE_METHOD.md), not the grammar of every report.

## Executed evidence

- Fixed offline CLI: 24 matched turns, repairs 22 to 14. Negation, quoted and other-speaker report, question, compound, unknown location and stated source did not falsely activate. The final repair after a deliberate detour changed wording but stayed a repair, without recovering expired evidence.
- 360 older control replies and non-timing traces identical; 279 Python tests passed; zero language-model calls.
- Replayed the earlier response-conditioned cellar visitor: repair 4/5 to 1/5. The final “There wasn't another knock after it” still failed. The branches use different visitor wording when the reply changes, so the aggregate is descriptive, not matched-item or independent-human evidence.
- No independent believability or film-voice rating, runtime integration into MINIMUS, rule generalization to other speakers, or main-branch promotion.

## MINIMUS Expression handoff

Reusable boundary: `pach_knock_report.KnockReportVisit(Individual(), visitor).turn(text)` returns `(reply, trace)`. For observation and conjecture, the output trace exposes `report={detail, modality, source}`, `proposed_cause`, and `cause_confirmed=false`. Treat all as conversation evidence, not permission, physical state or a belief update. The host still owns actual participant identity and evidence authority. This donor pairs contextual language realization with reciprocal follow-through. Recipient next test: replay the passage visit with the submitted report as evidence, then repeat with the report omitted and attributed to another participant. Detect loss or misattribution rather than letting wording count as authority. Original record location is retained only in raw input; the structured report currently stores the sound detail, not its location. Reuse the harness or contract; no new organ, model, or production dependency inferred.

Run from the repo root, with a fresh output directory:
```sh
D=evaluation/evidence/2026-12-16-knock-report
OUT=$(mktemp -d)
sha256sum -c "$D/cases.sha256"
python evaluation/pach_visit.py --mode hybrid-integrated-vocative-recognition-offline --cases "$D/cases.json" --output "$OUT/before.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-knock-report-offline --cases "$D/cases.json" --output "$OUT/after.jsonl"
python "$D/verify.py" "$OUT"
python -m unittest discover -q
```
