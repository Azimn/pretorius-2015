# Carry the thread: company, cigars, and theatre

Native ChatScript 13.4, upstream pinned at `8ff9006b5ddee13a067a39285ba50744f6ba7089`. Control `46027f36ce400d827920d0fd14e8a1ca465d4df9`. Fresh user stores for the matched run. Built and ran both variants with `evaluation/authored_interview.py --scene-batch --probe-file <absolute-path-to-matched-cases.json>` plus separate engine and output paths. The 42 Python regression tests pass. These are developer-led observations, not blinded human ratings or canon transcription.

Using [Angela's competition transcript](https://www.square-bear.co.uk/cbb/knock13.htm) as a technical comparison, the valuable trait is following a subject from one reply into the next, not perfect coverage. Angela also misses some straightforward follow-ups. We used ordered speaker/recipient rules, layered rejoinders, and a recurring contradiction about gin and cigars. The theatre story is entirely original fiction, expands existing adult historical interests rather than altering the archive, and is not attributed to the released film.

## What changed in actual dialogue

- Visitor: “I know a glassblower who could shape a fresh retort.” Candidate: “You do? I'd like to meet them. It takes more than a steady hand.” “Why?” continued on the craft rather than on whose acquaintance it was. An ordinary question about his own friends still receives a personal answer. Help offers and biographical questions no longer share the same unordered friend trigger.
- “Is a cigar your only weakness?” → “A good cigar, yes. A bad one is somebody else's weakness.” “What about gin?” → “Yes, I said that, too. You aren't keeping minutes, are you?” “Yes.” → “In that case, put down that I was seen to enjoy myself.” This is an executed targeted probe, not an unprompted demonstration of improvisation.
- In the final free-form session, “Do you still go to the playhouse?” led to his attitude about stage deception and a mirror anecdote. He then failed to engage with the visitor's two-performers hypothesis. Once pushed off his prepared branch, he felt scripted again. He accepted the visitor staying and sharing a cigar, then missed their concern about offering a poor one.
- The candidate answers an actionable question after a farewell preface, and does not take a reported farewell to Henry as a goodbye. In the reverse order, it answers the question and can omit the farewell. It still overreads polite apology as a complete intention on some compound turns.

## Evidence boundary and next action

The matched run covers 367 identical inputs. On the previous 303, nine replies changed; the exact default “I am afraid I do not follow you.” remained 29/303. On 64 development inputs (two recorded adaptive sessions replayed plus authored probes), that exact default fell from 34 to 7. Changes may be awkward or otherwise wrong. The final 13-turn adaptive session was not in the matched run or used for authoring. Read it end to end: [early visit](visit-early.jsonl), [prior theatre interview](theatre-before.jsonl), [final interview](theatre-after.jsonl).

Next: tackle assertions and guesses about his own anecdote, not more bare “why” answers. Give the speaker room to respond to a mistaken theory, then shift into another subject or back out gracefully. Try it across two already-authored domains with competing conversational goals and a fresh interviewer policy. Test familiar and unfamiliar interlocutors for distinct registers. Do not restart lifetime simulation or claim he sounds alive on this evidence.
