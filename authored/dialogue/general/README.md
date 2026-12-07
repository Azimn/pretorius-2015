# General conversational layer (candidate)

Addresses the dead-air failure in the 2015 visitor test series: the stock line
"I am afraid I do not follow you." appeared on 13 of 20 adaptive turns, and the
control script answered only the first sentence of any input.

## What changed (native ChatScript 13.4 layer only, no Python or architecture change)

1. **control.top**: one reply per input sentence (the style documented for Rose in
   ChatScript-Control-Scripts.md). Generic filler fires only when no sentence of the
   turn was answered and the sentence is the last one. The stock line is a last resort.
2. **general.top**: visitor requests (refreshment, sitting, warmth), mishaps, feelings,
   mentions of relations, whose-state-is-described rules (questions about his own
   tiredness vs a negated visitor state), delayed-answer repair, and sentence-type-aware
   last-resort replies (habit questions, modal questions, wh questions, statements).
3. **social.top**: speech-act families: questions about his habits by verb class,
   remarks addressed to him (appearance, overwork, accusation of pride, being called
   difficult), statements about the visitor's life (wishes, plans, folk remedies,
   leaving, money, breakdowns, ignorance admissions).

All lines are original. No film dialogue. Illustrative of the character's register,
not Thesiger's delivery.

## Results (native layer alone, scripted replays, NOT adaptive and NOT human evaluation)

Stock fallback before: A 31/36, B 27/34, C 28/32, D 28/33, original visit 19/20.
After: 0 everywhere. Generic-tier share of replies after:

| Set | Turns | Generic tier | Status |
|---|---:|---:|---|
| A | 36 | 2 | tuned against after first look |
| B | 34 | 6 | tuned against after first look |
| C | 32 | 5 | tuned against after first look |
| original visit | 20 | 11 | diagnostic only, phrasing partly covered by general rules |
| D | 33 | 25 | written before any D rule; three bugs fixed after viewing it |

**The honest number is D.** On unseen input about three quarters of replies still come
from the generic tier. Zero stock fallbacks means the engine no longer stalls, not that
the conversation is good. Several generic replies are acceptable in voice but not
responsive. Targeted replies are not all correct either; read the transcripts.

## Known remaining failures (from D and earlier sets)
- Questions needing a factual or personal answer (e.g. "What was he like?") get a
  deflection, never an answer.
- Ellipsis follow-ups ("And the worst?", "Not even in luck?") have no antecedent tracking.
- Narrative turns (a dog followed me) get backchannel only, no callback later.
- Doubled replies on two-sentence turns when authored reaction rules answer both halves.
- The held-out inputs (tea, clock, neighbor, miniature) are no longer clean held-out
  tests: general rules for refreshment requests, relations and clocks now cover them.

## Reproduce
```sh
git clone https://github.com/ChatScript/ChatScript cs && cd cs && git checkout 8ff9006b5ddee13a067a39285ba50744f6ba7089
P2015_CS=/path/to/cs python evaluation/general_harness.py authored/dialogue/general evaluation/general_sets/freshD.json out.jsonl
```
Use `-` instead of the variant directory for the previous scene-batch baseline.
Transcripts: evaluation/general_transcripts (before-*, after-*).
