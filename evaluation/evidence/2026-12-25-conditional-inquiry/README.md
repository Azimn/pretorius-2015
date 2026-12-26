# Conditional inquiry surface recovery (2026-12-25)

Research-only donor increment from cebff59598f37960c1445c3005e8df199c4d5169. The preceding held-out gardening visit lost its dialogue node when "Then suppose the cutting dies?" failed literal admission. The narrow hypothesis was that preserving the proposition verbatim while mapping familiar conditional question wrappers to existing patterns would recover an entire conversation, without loosening custody or authoring new science.

## Implementation and interface

Opt-in `hybrid-integrated-conditional-inquiry-offline` in evaluation/pach_visit.py; `pach_conditional_inquiry.normalize_conditional(body)` first preserves previous normalization, then maps "what happens if", "what would happen if", "then suppose", and "supposing" to the existing literal forms. The condition is not rewritten. The shared select_edge in pach_bounded_rejoinder requires exact pre-turn binding, single unquoted question, zero-call repair, exact delivered history pair and exactly one current graph match. No new dialogue, facts, model calls, action authority or memory mutation beyond delivered wording. Existing modes unchanged.

Behavioral donor: [ChatScript basic manual, rejoinders and simple patterns](https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Basic-User-Manual.md). Restrict a response to the immediately preceding delivered turn. No imported text or code. All subject matter and historical boundaries remain those of the reviewed existing authored inquiry graph; no new historical factual claim.

## Executed evidence

- 36 matched synthetic visits, 193 turns each arm (cases.json, raw new-before/after shards). Ten repair replies replaced by existing relevant graph lines, 183 unchanged, generic repair 33 to 23. All 24 exact/adverse visits preserved; two shadow "suppose" variants remain misses because their exact predicate is not in the graph. Neither a synonym guess nor a fallback to arbitrary graph text is allowed.
- 3 response-oriented transfer conversations, 20 turns each arm (transfer.json and raw shards). Generic repair 6 to 1. Prior gardening chain recovered all three missing turns, bookbinding recovered last turn, painting recovered first conditional but repeated second question still receives repair. These are authored/author-aware controlled probes, not independent human ratings or 120-turn qualification.
- 333 full unit tests passed (tests.log), including exact delivered history, ambiguity, negative condition and binding guards.
- 3,484/3,484 earlier actual CLI turns unchanged under replay_controls.py; one non-CLI probe file skipped as in prior replay. Comparison normalizes only mode and measured elapsed time.
- No live LLM, native MINIMUS integration, independent human/film fidelity or production promotion. Main untouched. Zero calls in targeted graph admissions.

## Reproduction

From checkout: python -m unittest discover; python evaluation/pach_visit.py --mode hybrid-integrated-inquiry-paraphrase-offline --cases evaluation/evidence/2026-12-25-conditional-inquiry/cases.json --output before.jsonl; repeat with hybrid-integrated-conditional-inquiry-offline and output after.jsonl; python evaluation/evidence/2026-12-25-conditional-inquiry/replay_controls.py. Repeat with transfer.json for chain probes.

## MINIMUS handoff

The portable operation is a tiny exact wrapper recognizer after the established PACH-style public receipt guard, not a model or new organ. A C99 implementation can use bounded prefix recognition, preserve the rest byte-for-byte and require one exact current-node edge. Do not add this to the native Expression branch without equivalent negative and historical regression tests. Next investigate repeat-question recovery when a terminal graph edge has genuinely been delivered; current terminal continuation expires correctly but offers no grounded repetition response. Independent acceptance remains outstanding.
