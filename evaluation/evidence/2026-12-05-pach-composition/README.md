# PACH compound-turn experiment 01

Parent: d21e3be4c97f17ec97d4c91b908eb2eb91f9061a. Opt-in modes hybrid-composed and hybrid-composed-offline; original pilot modes and frozen probes remain unchanged.

Observed pilot defect: the seating request in a compound turn was sent entirely to the model, which could miss the second act or substitute a farewell. This experiment conservatively recognizes a punctuated opening greeting or seating request, delivers its authored reply and routes the remaining independent utterance through the existing arbitration. It records one public turn and component routes, preserves visitor-scoped recall, and prohibits partial-clause memory admission. A failed residual is explicitly tagged repair; the authored opening does not earn full-turn credit.

Source methodology: existing PACH pilot and the Wilcoxes' topic/responder approach described in evaluation/CONVERSATION_FIRST.md. No donor lines or new historical memories imported. Illustrative intended composition (not actual LLM output): visitor asks to sit and reports an unpleasant morning; the seating invitation is supplied by the authored mechanism, and a separate residual reply is generated or repaired.

Run python -m unittest -v test_pach test_pach_composed, then replay evaluation/pach_probes.json in the original hybrid and hybrid-composed modes on the same pinned Qwen and Gemma models. Compare component coverage, ownership, full-turn quality, voice, model calls and latency. Add separately authored held-out conversational probes before tuning. Do not count stub generator tests as model results. Local execution is blocked by DNS in this chat environment; normal repository CI is the validation path. No verified quality improvement or new model transcripts at commit time.

Known limitations: punctuation and a small set of opening acts only; no general proposition or reference resolution, no semantic validator, no durable learning. A generated residual can still miss the point or repeat the opening with different wording. No change to adult history, identity, or developmental checkpoints.
