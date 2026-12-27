# Close a contrast inquiry when the visitor declines to qualify it
Dec 27 2026, 01:10 CT wake. Baseline 8ff53952877cbf8d3c424346131b9f118af992df, isolated donor. Main 6de4c607866873a626fd2efc99e58421b0a08f40 and handoff ba1ea86e30b281e0515f6ba74e5541926d07f57c read before editing. No changes to main or handoff.

## Observed defect and result
Once the Doctor had asked whether a visitor enjoyed setting type by hand on busy days or generally, the old contrast clarification route correctly expired if the visitor declined but returned generic questioning: "Which part do you want my opinion on?" Reader-facing boundary recognition was missing. Candidate instead closes once, in character: "Very well. One needn't set every preference in type." Original first-context claim is preserved as visitor speech, second context stays unknown. No interrogation, inferred answer, durable memory, or obligation. Trade and hobby are not interchangeable. Subsequent unrelated turns are left to the old runtime, even if their generic repairs are awkward.

18 frozen visits, 70 turns per arm: generic repair 19 to 12; seven replacements, two repair rotations, 61 normalized rows unchanged. Eleven complete control visits unchanged (answered, compound, conditional, fully specified, negated, no binding, pivot/expiry, question, question-only, quote and uncertainty). Four adaptive visitors chose their next turns from actual preceding outputs; 16 turns per arm; prior eight generic repairs, candidate four scoped closures and four ordinary social closings. No model calls. 501 full unit tests pass. Author-aware development, not independent quality rating.

## Transfer to MINIMUS Expression
pach_contrast_decline.py, pure contrast_decline_response(slot,raw) -> authored line or None. Reuse contrast clarification's single adjacent per-visitor pending tuple, only when reply was actually delivered. Allow full-match explicit refusal, preserve prior known context and unknown sentinel for second context, consume once. Do not reinterpret the visitor's silence, uncertainty or topic change as refusal; do not create a belief. If no match, use prior routing. Native C99 stage needs its own delivery/visitor identity bindings and tests, not blind transplant. Python adapter ContrastDeclineVisit uses the prior opt-in mode, changes only zero-call generic repairs.

## Source-grounded rationale
Bruce Wilcox, ChatScript Advanced User's Manual, user variables/facts and pending versus committed output, https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Advanced-User-Manual.md : distinguish transient conversational state from permanent facts; use committed delivery as binding, not hypothetical draft. MIT repository metadata verified in the preceding fourth-cycle review, no code or wording copied.
Routledge, Manual of Etiquette, IV Conversation, https://www.gutenberg.org/cache/epub/12426/pg12426-images.html : regard a visitor's topic without prolonging it through needless argument, and listen. Period courtesy reference only, public domain US. The Doctor is a restrained, independent scientist, not a relentless interviewer. No audiovisual review this wake; film fidelity independent gate remains open.

## Reproduce
    python evaluation/pach_visit.py --mode hybrid-integrated-contrast-clarification-offline --cases evaluation/evidence/2026-12-27-contrast-decline/cases.json --output /tmp/before.jsonl
    python evaluation/pach_visit.py --mode hybrid-integrated-contrast-decline-offline --cases evaluation/evidence/2026-12-27-contrast-decline/cases.json --output /tmp/after.jsonl
    python evaluation/evidence/2026-12-27-contrast-decline/adaptive.py /tmp baseline
    python evaluation/evidence/2026-12-27-contrast-decline/adaptive.py /tmp candidate
    python -m unittest discover -q
    python evaluation/evidence/2026-12-27-contrast-decline/replay_controls.py

Frozen fixture hashes verified, actual transcripts split into byte chunks. Concatenate in suffix order and verify raw.sha256. Python 3.12.16, no dependencies added. No independent human ratings, native C99, live visits or final two 120-turn qualification runs. Next targeted defect: the visitor explicitly corrects the premise of a contrast clarification (e.g. says both activities occur in the same circumstances); do not silently rewrite older commitments or unrelated visitor facts.

Historical replay: 5,808/5,808 exact normalized rows; one nonconforming fixture excluded (history.json).
