# Proposition and initiative: bounded live pilot

This cycle is an **opt-in** Python overlay on the existing ChatScript 13.4 visitor runner. It adds a proposition record (relation, participants, polarity, and modal status), a data-only model of each story's known observations and competing explanations, evidence-based selection, and a timed conversation opportunity. It does not write to the learner, import a new persona, use a network model, or change the default native rules. It is not a general-purpose semantic parser, an autonomous individual, or proof that the character is fun to talk to.

## Run

Use a disposable local copy of ChatScript at `8ff9006b5ddee13a067a39285ba50744f6ba7089`. From the project root:

```sh
python evaluation/authored_interview.py --chatscript /path/to/disposable-13.4 \
  --output live-propositions --scene-batch --interactive --proposition-visit \
  --visitor-role visitor --idle-seconds 22
```

`--visitor-role collaborator` selects a limited authored register variation, not inferred interpersonal identity. `--idle-seconds 0` turns off timed replies. An idle reply can happen only in a disclosed story with a live proposition, at most once per pause and twice per visit. The pilot's story context expires and can be explicitly left or picked up again. The overlay has session state only. On returning to native dialogue after a sidecar reply, it uses a new native turn context rather than letting ChatScript see an imaginary previous reply; broader native continuity across that boundary remains a limitation.

## Evidence already executed

- **Core:** 60 local unit tests passed. New tests include an alternate observation intervention that reverses a fixed utterance's assessment, an independent data-only chime case, polarity alternatives, evidence follow-up, departure, and explicit topic recovery.
- **Native control:** 404/404 published comparison replies reproduced exactly using fresh native users with the opt-in flag off. Prior comparison is pinned to [9c2bea4](https://github.com/Azimn/pretorius-2015/commit/9c2bea424c4bad7860f31edb6902d7d10aba3537).
- **Actual adaptive runs:** [first-time visitor v1](adaptive-visitor-v1.jsonl), [separate collaborator v1](adaptive-collaborator-v1.jsonl), and [first-time visitor v2](adaptive-visitor-v2.jsonl). V1 and v2 are explicitly separate. These contain 15, 13, and 9 visitor turns. In both first-generation conversations Pretorius offered a relevant observation with no input during a real pause. These were short model-driven rehearsals, not blinded humans and not 20-minute sessions.
- The visitor treated no glass and a second performer as compatible but distinct ideas. Pretorius distinguished uncertain glass from evidence for the second performer. A different story, the stopped clock, used its own observed tilt behavior to weigh a weak spring differently from a jam. An alternate lab hypothesis about an imperfection received uncertainty rather than an invented fact.
- **Failures kept:** v1 initially handled two parts of a combined mirror theory independently without crediting their joint explanation. It confused a disavowal with a claim, missed indirect questions about a flask and clock, and could prematurely close on a polite preface. V2 handles explicit resumption of an earlier assessment after a drink interruption and a final farewell, but still abstains on unfamiliar comparative syntax, misses an oblique reference to the same glass, and does not reliably repair when the visitor describes the prior misunderstanding. “I am afraid I do not follow you” remains a common mid-visit failure.

## Benchmark protocol before a quality claim

Freeze candidate and native control and use separate session IDs. Alternate A/B order. Brief one first-time visitor and one familiar collaborator with goals, not exact prompt/response pairs. Each should offer a tentative theory, a rival, and a correction; interrupt with an ordinary concern and return indirectly. Repeat in a third scenario neither interviewer nor writer used to tune the logic. Score evidence relevance, naturalness, continuity/repair, initiative, and voice separately (absent, intermittent, sustained). Mark where the visitor must rescue the exchange. These short runs are engineering evidence only. A human test needs actual twenty-minute opportunities, first immersion break, voluntary early stop, enjoyment and desire to continue, and the person's own explanation. Do not substitute a count of messages for that gate.

## Film access and next executable decision

The [AFI synopsis](https://catalog.afi.com/Film/5831-BRIDE-OF-FRANKENSTEIN) and published [laboratory](https://www.youtube.com/watch?v=K7AKLKQqfj4), [crypt](https://www.youtube.com/watch?v=3rcxMDaDYL4), [pressure on Henry](https://www.youtube.com/watch?v=yQ8PoAkZnew), and [finale](https://www.youtube.com/watch?v=o1Izq-E3o7Y) excerpt listings were checked. The browser did not verify audiovisual playback. A public player page exposed format metadata but no directly usable media source through the available routes. [Universal lists the full feature](https://www.universalpicturesathome.com/movies/the-bride-of-frankenstein-1935); it was not accessed or purchased. No cadence, gesture, or timing observation is claimed, and the complete audiovisual gate remains open.

Next, support relational comparisons and repairs without confusing a referenced claim with an endorsed one, and test implied case references across a true subject change. Keep the explicit off switch and compare with the full Rosie donor's breadth without adopting its persona. Continue film review from lawful playable material and annotate interlocutor, register, pauses, gesture, and runtime writing implications by scene.
