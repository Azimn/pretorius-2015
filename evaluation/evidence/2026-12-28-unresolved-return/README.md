# Return to an unresolved inquiry

2026-12-28 UTC / December 27 Central. Parent 1b2539781d9be951ae93a616df446953897ce331. Isolated donor branch; no production change.

Previously, after the Doctor explicitly left a scientific question unresolved and the visitor returned to it, his answer was a generic request for clarification. A closed conversation is not a solved question. The new opt-in `UnresolvedReturnVisit` preserves one bounded, actor-local receipt of the last explicit unresolved close, its exact delivered inspection reply and report, topic, and finding kind. On a matching explicit return within eight intervening turns only, it asks the appropriate missing question. The following report must match the same actor and delivered prompt; an unrelated next turn expires it. Reports remain attributed, not verified. No world state, durable opinion, commitment, assent, or question resolution is changed. New closure replaces the one slot. Neither restart persistence nor cross-visit recall is promised.

Example: after an unknown result and unrelated topic, a visitor returns to the obedient apparatus. Instead of asking what they want to find out, the Doctor asks whether it could record an inconvenient result. A reported single possible result is treated as evidence of a demonstration rather than independent verification.

Frozen matched fixtures executed before implementation: 966 turns per arm; 246 to 198 generic repairs; 30 reopened questions and 18 reopened reports. 912 exact rows, six additional changes to generic repair wording after an intervening acknowledgment (same route; still weak). Wrong-topic, quote, compound, expired, no-close and bare-report controls untouched; report after intervening acknowledgment remains generic. Six response-contingent visits per arm (90 turns each), including a successful independent topic pivot, reduced 12 repairs to zero. All 602 unit tests passed, including actor separation, closure/source tampering, unknown versus unsubstantiated report and single-use behavior. All 17,387 historical turns unchanged, one non-dictionary historical probe skipped; exact source and fixture Git blobs recovered against the parent tree. Actual opt-in CLI replay yielded all 966 identical input/reply rows against direct runtime execution. No neural inference.

Commands from repository root:
```
python evaluation/evidence/2026-12-28-unresolved-return/replay.py baseline
python evaluation/evidence/2026-12-28-unresolved-return/replay.py candidate
python evaluation/evidence/2026-12-28-unresolved-return/adaptive.py candidate
python -m unittest discover
python evaluation/evidence/2026-12-28-unresolved-return/replay_controls.py
python evaluation/pach_visit.py --mode hybrid-integrated-unresolved-return-offline --cases evaluation/evidence/2026-12-28-unresolved-return/cases.json --output /tmp/return.jsonl
```
Raw transcript archive: concatenate lexically sorted parts, check archive SHA-256 in raw.sha256, unzip, verify each extracted file. Frozen inputs and metrics included. Author-aware controls only; no independent judgments of quality.

Donor: ChatScript Basic User Manual (12.31, revision 2022), https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Basic-User-Manual.md: output-bound rejoinders and one-use responders. Reuse the response-conditioned mechanism, not its text or code. Period intellectual reference: Mill, A System of Logic, seventh ed. (1868), Book III, ch. XIV, section 4, https://www.gutenberg.org/files/35421/35421-h/35421-h.htm : an independent observation can support an inquiry, but an untested conjecture is not established. No claim the character read this text. No audiovisual film review this run.

MINIMUS Expression handoff: port the receipt as a single actor-scoped topic ID, original report ID/kind, delivered closure ID, expiration turn, and one-use reopened prompt ID, verifying source and delivery at each transition. Distinguish this short-lived local state from authoritative factual memory; keep native C99 runtime and release gates unchanged until actual integration tested. Next: explicitly ask for reassessment after the reopened report, without reopening stale findings or reusing an assessment after a topic pivot; consider robust reply to an acknowledgment in the middle. No promotion until independent conversational/film and native gates.
