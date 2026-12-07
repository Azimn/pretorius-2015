# Visitor follow-ups: track what was said before answering

An opt-in pass over the existing general-layer review branch, not a new
runtime. It reuses the developmental discourse layer's event verb frames. No new
external runtime dependency.
The visit retains a bounded, visitor-attributed record of a simple report,
two competing referents, or an explicitly corrected object. When Pretorius
asks where a thing was found or last seen, the next short location fragment
can now answer him. A separate scoped parse avoids carrying negation across
a comma-marked independent clause in the authored story pilot. "The latter?"
can select the second of two assessed alternatives, but not after an explicit
closure. All state is per visit; the default path and the original proposition
pilot remain available.

## Test evidence

- Four frozen replays, 22 turns in each mode, through the real ChatScript 13.4
  hybrid CLI (engine source revision `8ff9006b5ddee13a067a39285ba50744f6ba7089`).
  Baseline matched the specified behavior on 12/22 routes; candidate 22/22.
  That includes seven negative-control turns expected to fall back and some
  unchanged story turns. **This is a targeted route test, not a general
  conversational-quality score.** Neither mode emitted a blank.
- The control treated the second actress as negated in "There was no glass,
  while a second actress stood behind it." The candidate marked both clauses
  positive as propositions (no-glass is an absence proposition) and considered
  only the second performer on "And the latter?"
- The frozen input file's SHA-256 before the implementation was
  `29a9667907c563f0d8a414e4b6a6d3cca163eab067583d201d6001e0f9415d5e`.
  It intentionally includes the previously documented mixed-clause bug, not
  only unseen inputs.
- Three short, model-led live visits, with each new visitor turn written after
  reading the actual reply. The first found a consequential failure: he asked
  where a bell was found, then did not recognize the answer. The second
  exercised the repair on a different object, recovering where the visitor
  last had a brooch without claiming that was where it was lost. The second
  and third logs predate wording adjustments. In the third, he remembered
  the spectacles and where they were last seen but stumbled on number
  agreement (the final reply no longer uses that pronoun). He still ignored the second
  sentence about the torn seam, the visitor's choice about repairing the coat,
  and a follow-up embedded in a two-sentence turn. No visit involved a human.
- Every previously published default reply matched exactly in the 404-turn
  replay. The local unit suite passed all 66 tests.

The work still does not establish film fidelity, an ability to sustain a
20-minute human visit, or good answers to unfamiliar theories, comparisons,
and multi-sentence follow-ups. General factual questions about his biography
remain a different problem from recalling reports supplied by the visitor.

## Rerun

Use a fresh disposable ChatScript checkout at the pinned revision. Keep its
`USERS` directory free of previous experiments.

```sh
python -m unittest -q
python evaluation/followup_replay.py --chatscript /path/to/ChatScript --output replay.jsonl
python evaluation/authored_interview.py --chatscript /path/to/ChatScript \
  --output live-visit --general-layer --interactive --proposition-visit \
  --visitor-followups
```
