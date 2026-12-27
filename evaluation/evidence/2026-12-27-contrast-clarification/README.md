# Clarify a missing circumstance in a visitor's contrasting answer
2026-12-27, 00:10 CT wake. Isolated donor, base 2247877ed71ff70c418fdb19db43e8aae41bfc00. Main preflight 6de4c607866873a626fd2efc99e58421b0a08f40 and integration handoff ba1ea86e30b281e0515f6ba74e5541926d07f57c; not edited. Main's actual pach_delivered_motives.py already handles fully specified pairs and adjacent recall, but not a missing qualifier. This donor tackles the latter and is not a competing production merge.

Observed: after asking which part of printing a visitor likes best, the prior runtime responded to "I like reading proofs on quiet days but I like setting type by hand." with a generic opinion repair; the next "On busy days." got another generic repair. Candidate preserves known scope and explicitly asks about the missing circumstance. It resolves one adjacent explicit answer, leaves uncertain/unsupported context unset, never makes inferred durable preference, and does not require the visitor to answer. No cross-visitor binding or repeat/late consumption. Example: "Ah, the proofs on quiet days. And setting type by hand: on busy days, or generally?"

## MINIMUS reusable seam
pach_contrast_clarification.py: contrast_question(typed_slot, raw) -> ((first_kind, first_context, second_kind), authored_question) or None; contrast_answer(state, raw) -> (explicit_context, authored_reply) or None. In C99 Expression, bind the delivered question identity + visitor + adjacent turn counter; retain the finite three-field tuple only after verified delivery; clear on next turn even if unmatched. First label is quiet/busy, second is unknown until the exact response supplies quiet/busy/general. Respect stronger existing actions/routes, no belief or commitment writes. Python shim ContrastClarificationVisit is opt-in and only supersedes zero-call repair. Native C99 not yet integrated or qualified.

## Actual comparison
Freeze cases.json and adaptive.py before implementing; fixture.sha256 verifies both. 18 fixed visits, 63 turns per arm: generic repair 28 to 13, 15 converted to scoped question/answer, six other repair trace/wording rotations, 42 entire rows unchanged after masking mode/elapsed time. Nine entire adverse/control visits unchanged (fully qualified, mixed, unanchored, same, negated, quoted, compound, cross-subject, conditional). Adaptive visitors actually selected their next turn from received questions: four independent scripted profiles, 16 turns per arm; prior four generic repairs plus four missed-answer corrections, candidate eight scoped clarifications/resolutions; no model calls. Development probes, not independent quality or film fidelity. 495 unit tests passed. Raw logs in byte chunks, reconstruct with cat in lexicographic order, see raw.sha256. Python 3.12.16 Linux; no new dependencies.

## Fourth-cycle source review, mechanism only
- Colby et al. (1971), Artificial Paranoia pp 21-22, https://courses.cs.umbc.edu/671/fall13/resources/colby_71.pdf : contextual options can steer dialogue; ambiguous input becoming hostile suspicion is a negative control, never transfer pathology. Copyright retained, no source text.
- Bruce Wilcox, ChatScript Advanced User's Manual, revision 4/24/2022, rejoinders section https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Advanced-User-Manual.md and actual HARRY introductions.top https://github.com/ChatScript/ChatScript/blob/master/RAWDATA/HARRY/introductions.top : reply-conditioned next-turn alternatives, fall back to global routing. GitHub repository metadata MIT license. No copied code or text.
- ALICE that.aiml pinned https://github.com/drwallace/aiml-en-us-foundation-alice/blob/06bf75be7749424de9a3239958cca8e3fe2340eb/that.aiml lines 1-45 and 55-69: GPL header; exact previous response conditions short answers, speaker binding important. No code or text copied.
- Routledge's Manual of Etiquette, IV Conversation, https://www.gutenberg.org/cache/epub/12426/pg12426-images.html : listen and avoid protracted interrogation. Public domain US. One brief clarification, avoid trapping a guest in a repeated question. Original authored lines, no period speech claims from generated responses.
- Released Bride of Frankenstein (1935), sole canon. McClelland cue sheet and TCM are reference leads only, no audiovisual playback this wake. Character restraint rather than default assistant apology; independent voice review still needed.

Run:
    python evaluation/pach_visit.py --mode hybrid-integrated-contextual-motives-offline --cases evaluation/evidence/2026-12-27-contrast-clarification/cases.json --output /tmp/before.jsonl
    python evaluation/pach_visit.py --mode hybrid-integrated-contrast-clarification-offline --cases evaluation/evidence/2026-12-27-contrast-clarification/cases.json --output /tmp/after.jsonl
    python evaluation/evidence/2026-12-27-contrast-clarification/adaptive.py /tmp baseline
    python evaluation/evidence/2026-12-27-contrast-clarification/adaptive.py /tmp candidate
    python -m unittest discover -q
    python evaluation/evidence/2026-12-27-contrast-clarification/replay_controls.py

Remaining: no independent human voice ratings, native integration, live visits, or two fresh 120-turn acceptance runs. Never promote based on these diagnostic results. Next: explicit visitor declines to qualify the contrast; test an authored graceful closure against repeated questioning.

Historical replay: 5,745/5,745 exact normalized rows, one nonconforming fixture explicitly excluded (history.json).
