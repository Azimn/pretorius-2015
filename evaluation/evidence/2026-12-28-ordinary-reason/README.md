# Ordinary reason requests, 2026-12-28 9:10 PM CT

Baseline: 42803f9ded8f6d3938f1acd8cdba9a7521093511, branch research/dot-pach-ordinary-dialogue-01. The full Dec 6 integration handoff was retrieved. Latest preceding receipt selected the next ordinary conversational defect outside the testimony pipeline. All visitor dialogue is synthetic; no native MINIMUS, production, or main branch changes.

## Observed defect and donor

The Doctor already has 12 original, topic-specific authored reasons, but a visitor who says "Could you explain the reasoning behind that?" or "I don't quite follow your reasoning." gets the generic "Which part do you want my opinion on?" after his own just-delivered opinion. The issue is not missing personality or cognitive state; it is a missing ordinary linguistic entrance to the existing reason. The original reason mechanism, pach_opinion_reason.py, already binds the exact delivered single-card turn or its immediate acknowledgment, with a one-use budget. The downstream challenge node consumes the existing reason delivery route. This implements the topic-specific responder/rejoinder pattern of the previously reviewed [Suzette](https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md#design-issue-topics), not an import of dialogue. The period source and film boundaries are unchanged from the preceding review; no audiovisual review or new historical claims were made.

## Implementation and portable interface

Add a protected reason-selection method whose default returns exactly the previous function result. Opt-in OrdinaryReasonVisit overrides that method with five narrow standalone request families (three questions, two indirect declarations). It supplies existing original authored speech only after the parent class proves the previous actor-local receipt, at most once, and only when the earlier route is an unhandled zero-model repair. No prompt rewriting, new topic, historical biography, preference, factual claim, agreement, commitment, or world-state update. It leaves existing reason and challenge semantics unchanged.

For MINIMUS Expression: the reusable gate is asks_reason(raw), a strict full-clause match with quotation/compound exclusion. The gate is not an authorization or fact. Accept only a verified actor-local last delivered reason-bearing opinion/ack receipt, exact topic in the existing authored reasons, unspent reason budget, and otherwise-unhandled reply. Emit reason text, retain original user input, record delivery and spend one follow-up. The subsequent challenge consumes that actual reason receipt, not predicted sentiment. Native implementation may use exact finite phrase tables instead of Python regex; keep original actor, topic, turn ID and use budget. Do not alter the certified native system on this evidence alone.

## Results

Frozen before candidate: 214 visits, 687 actual turns per arm. 120/120 requested reasons recovered versus 0/120 baseline (all 120 repairs). All 94 negative/original-phrasing control visits exact. Downstream challenge and evidence criterion reached in 50/60 each; the other 10 cases still fail on the ordinary coercion wording "But he offered him a choice." Twenty changed generic repairs in these failed sequences are explicitly not counted as improvements. Total 447 matched rows exact, 220 repairs replaced by grounded speech, 20 changed repairs. Actual CLI parity for all 687 candidate rows; no residual model calls in either arm. Six separate author-aware adaptive pairs with unused forms: 5/6 candidate vs 0/6 baseline; "What led you to think that?" remains unsupported. No independent human or film qualification, no broad generalization gate satisfied.

Example: On the apprentice question, "I don't quite follow your reasoning." now produces "The boy may have noticed something I have overlooked. I would rather hear his objection than discover it in the wreckage of the apparatus." That is a substantive reason tied to his previous words, without becoming a helpful generic narrator.

Reproduce:
```sh
p=evaluation/evidence/2026-12-28-ordinary-reason
(cd "$p"; sha256sum -c freeze.sha256)
python "$p/replay.py" baseline > "$p/before.jsonl"
python "$p/replay.py" candidate > "$p/after.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-ordinary-reason-offline --cases "$p/cases.json" --output "$p/cli.jsonl"
python "$p/fresh.py" > "$p/fresh-results.jsonl"
python "$p/compare.py"
python "$p/replay_controls.py" > "$p/historical-metrics.json"
python -m unittest discover
```
Use xz -dk for raw compressed logs. Next: inspect the witnessed ordinary coercion challenge failure and add only a source-bound equivalent if verified, or pursue another ordinary conversation gap. Keep the independent 85% gate, voice review, and native donor integration open.

Full regression: 676 tests passed in 117.003 seconds. Prior compatible executable fixtures preserved all 138,060 response/trace rows exactly; the incompatible 2026-12-12 referent probe is explicitly listed as skipped. Current main and integration handoff refs were checked unchanged. Runtime described in runtime.json.
