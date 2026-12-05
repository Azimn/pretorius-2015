# Donor-context cycle: hear the visitor's theory

Control: `360c6fbacc7f51e5fa2ee30308b62a7ff8e11b01`. Both controls ran the native ChatScript 13.4 engine from `8ff9006b5ddee13a067a39285ba50744f6ba7089` against the same 404 inputs with separate user stores. Reproduce with `evaluation/authored_interview.py --scene-batch --probe-file <matched-cases.json>` and the normal engine/output arguments. The 42 Python regression tests passed. No runtime LLM, imported donor dialogue, or new cognitive subsystem.

## Donors used, not merely indexed

- [A.L.I.C.E. Foundation](https://github.com/drwallace/aiml-en-us-foundation-alice/tree/06bf75be7749424de9a3239958cca8e3fe2340eb): inspected `that.aiml` (1,220 category-level previous-output conditions) and the `srai` reductions. Adapted the mechanism: route a short theory by what Pretorius himself disclosed rather than by its words alone. Code and response text were not copied.
- [RiveScript tutorial](https://www.rivescript.com/tutorial/) and the already pinned MIT example index: prior-reply condition with a local continuation, deliberately not an open-ended reflection. Implemented with existing ChatScript functions and nested rejoinders; the partner can respond to the disagreement, not just ask “why”.
- [PARRY restoration](https://github.com/Jaasssoooonnnnn/Parry-the-Paranoid/tree/c2fdf40ec98ceee72d056867582c29cab791a6df): inspected `answer`, `answer1`, `answer2` and `ansvar`, which distinguish a specific question from its parent topic and permit a return to the parent. The port's RFC 439 replay matched 55 of 62 expected replies under its own comparison; this is a separate historical control, not a score against Pretorius. Adapted bounded parent-topic resumption, not PARRY's diagnosis, vocabulary, bank, or private state.

Commit stores only original writing and synthetic Pretorius test transcripts. The mirror and vessel are fictional adult anecdotes, not asserted experiences or audiovisual transcriptions.

## What played back

All 367 previously frozen replies were identical. On the added 37 development inputs (13 from the last adaptive transcript and 24 authored probes), 14 changed and the exact recurring default fell from 21 to 8. The trace of the published conversation is the evidence, not the fallback count. The new `mirror`, `vessel`, and `henry` context windows are per native user, limited to four subsequent input turns unless refreshed and explicitly releasable. Topic closure and fresh-session negative probes passed for the reported cases; exact expiry boundary and cross-session behavior have not been independently stress-tested.

- Mirror: a doorway theory is answered as a theory. A separate probe interrupts with a cigar, then returns explicitly to the mirror. After the visitor explicitly drops the topic, an unattributed comment about two women does not restart it.
- Vessel: the visitor suggests unequal heating; Pretorius admits he hadn't considered it and says what he'd examine. The first candidate's “yes, just above the neck” answered a weaker match; giving the competing hypothesis priority repaired it.
- Register: brief practical reassurance is distinct from an elaborate appeal to Henry, with an impatient turn when challenged. This is a comparison of authored variants and runtime routing, not evidence that the film's entire performance range is captured.

The [fresh thirteen-turn visitor interview](fresh-visit.jsonl) was not replayed in the matched corpus and was not used to tune this commit. It reenacted the broad failure: a fresh assertion that one side gets hotter was missed; more direct uneven-heating language worked; “empty frame” and the question about how he would check were missed. The visitor's own relief, change of subject, and goodbye are still often more natural than the Doctor's replies.

## Five open failures, in working order

1. Proposition recognition is brittle: empty frame and asymmetric heat were missed without the expected words.
2. Short follow-ups about evidence and uncertainty fail after the subject shifts, even though the parent story is still in scope.
3. The Doctor still mostly reacts; sustaining and initiating a new subject after a completed anecdote is weak.
4. Register changes route on direct prompts; recognition of personal stakes, clipped delivery, and shifts mid-encounter remain thin.
5. Compound social turns often spend their reply on an apology or offer and miss the decision the visitor asked for.

Next executable step: test proposition families across two different anecdotes, plus held-out recognition of contrast, evidence and uncertainty. Contrast first-time visitor and familiar collaborator. Include a stale-context control and a second free-form interviewer. Keep the film's tempo and register evaluation distinct from execution coverage.
