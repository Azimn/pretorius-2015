# Explicit correction of adjacent contrast, 2026-12-27

Baseline f9f07c495b74ec9c19fed125caa1d71083a54200. Main was independently checked at 853b84dee286e708c7080e04e2ff82b157ed8685; integration handoff ba1ea86e30b281e0515f6ba74e5541926d07f57c. Only the isolated donor branch changes.

In an ordinary printer's visit, the physician asked whether the second motive applied on different days. The visitor explicitly corrected the premise: "I meant both on quiet days." Baseline asked a generic opinion question instead. The candidate acknowledges that both motives share the explicit scope, including when the visitor explicitly changes the first scope. It never fabricates an answer, commits a durable preference, or modifies visitor facts. A second correction without a fresh binding cannot reactivate this route.

## Reusable donor seam
- `pach_contrast_correction.py:contrast_correction(state, raw)` is a pure recognizer/renderer over the delivered contrast state tuple (first answer kind, original context, second answer kind) and the current statement. It returns a replacement context and original line or None.
- `ContrastCorrectionVisit` extends the existing opt-in decline visitor. Requires same adjacent delivered question, zero-model-call repair, no stronger route; consumes the slot once. Trace preserves origin, prior context and correction source and marks durable facts/preferences/commitments false.
- MINIMUS may reuse the guarded state transition with native actor-specific conversation binding; this is not a C99 port or production integration.
- ChatScript Advanced User Manual, Self-Reflection (https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Advanced-User-Manual.md), documents output sentences as transient facts associated with rule/topic metadata. Transfer is explicit output binding rather than input-only matching. Routledge's Manual of Etiquette, conversation section (https://www.gutenberg.org/ebooks/12426), counsels listening and not pressing one occupational subject indefinitely. Transfer is a brief acknowledgment instead of another examination. No source code or dialogue copied. Prior fourth-cycle review remains separate. No audiovisual review claimed.

## Actual offline execution
Frozen before implementation: cases.json and adaptive.py, hashes in frozen.sha256. 18 visits, 69 turns per arm. Generic repair 16 to 9, seven scoped corrections, one subsequent repair rotation, 61/69 exact normalized records. Eleven entire controls unchanged (quoted, negative, conditional, compound, question, ambiguous, single qualifier, refusal, unbound, expired, and fully specified). Four response-contingent visitor paths, 16 turns per arm: baseline eight repairs, candidate four scoped corrections and four ordinary salutations. Seven new unit tests; 508 total passed. Historical replay 5,878/5,878 exact; one nonconforming fixture excluded and named in regression.json.
Raw logs split into byte-preserving numbered parts; concatenate in lexical order and check raw.sha256. Generated traces are not human quality judgments. Native C99/lived visits, blinded voice and independent human gate remain pending. No promotion.

Next: explicit correction of only the first motive qualifier while second remains unresolved; ensure it does not silently answer the second, and avoid keeping stale one-turn custody.
