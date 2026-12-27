# MINIMUS Expression donor: uptake is not agreement

2026-12-27 11:10 America/Chicago scheduled wake. Baseline 2b2593020452f2cadc7c55da50e83925ee0d848d; verified source tree 47e3fae19cf7d64ff0d34ef87447ab1c00786bb5. Synthetic visitors only; Python 3.12.16, x86_64, no model invocation.

## Demonstrated gap and change

After the Doctor actually delivers a specific objection to a visitor's premise, he treats "I see your point," "I hadn't thought of it that way," and "I am still not convinced" as if the visitor had asked a vague question. We froze 54 matched visits (234 turns per arm), including quotation, negation, compound question, wrong speech act, absent objection, unrelated pivot, and repeat controls before implementing. Actual runtime repairs fell from 60 to 42: 18 relevant acknowledgments/dissent closures replace generic clarification, 18 repeat repairs merely change fallback wording, 198 rows are exactly equal apart from mode/timing, and all 36 adverse/control visits are unchanged. Calls: zero in both arms.

In six additional response-contingent synthetic visits (30 turns per arm), alternate understanding/dissent phrasings enabled a natural change of subject in all six candidate visits, rather than a chain of clarification. Repairs 12 to 0; the last turn diverges by design in that exercise, so it must not be reported as twelve matched improvements. The fixtures are author-aware, not a held-out human evaluation. Repeated uptake after the node closes still produces generic repair. Neither voice fidelity nor the broad conversational acceptance gate follows from these results.

## Mechanism and transfer

New opt-in mode `hybrid-integrated-challenge-uptake-offline`, file `pach_challenge_uptake.py`. The pure selector `challenge_uptake(raw, topic)` reuses existing single-statement and understanding/distinction/novel-perspective classification, adds explicit continued dissent, and selects original brief closers. It accepts only the relevant authored challenge topics. The adapter retains only a transient key bound to the exact prior delivered challenge, visitor and turn. It consumes on the next turn and replaces only a zero-model-call generic repair. No concession, durable preference, verified fact, permission, or task is inferred. Parent routes and actual history remain authoritative; an unrelated new question follows ordinary routing. Quote, compound, negation, query, ambiguous agreement, new visitor, absent delivery and intervening topic controls cannot activate the slot.

For native C99 Expression, carry a transient delivered utterance ID, actor and turn witness with a small move classification (understanding, distinction, alternate perspective, continued dissent). Emit the matching short line on otherwise unmatched single declarative uptake, clear the witness, and route unrelated topics normally. Do not update belief or consent state based on acknowledgment; do not require a closing statement or repeat the argument. This is a reusable scoped social mechanism, not an instruction to make Pretorius deferential.

## Grounding

* [TADS 3 author documentation](https://www.tads.org/howto/t3conv.htm), ConvNode entering/leaving and nested topic lookup: re-read the actual descriptions of a context-specific response and automatic exit after unrelated replies. Borrow the temporary conversational position and ordinary fallback, not code, sample wording, or exclusive topic lock.
* Edith B. Ordway, [The Etiquette of To-day](https://www.gutenberg.org/cache/epub/22417/pg22417-images.html), 1918, 1920 revised edition, Chapter IV. Read the discussion of fair hearing for convictions and avoiding a compulsive last word. This supports distinguishing disagreement from the demand for assent. The spoken lines are original inferred character writing; we do not impose period etiquette as a fixed personality or claim these are film lines.
* No film audiovisual review, native MINIMUS integration, independent human voice assessment, or main merge.

## Reproduction

```
python evaluation/pach_visit.py --mode hybrid-integrated-opinion-challenge-offline --cases evaluation/evidence/2026-12-27-challenge-uptake/cases.json --output baseline.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-challenge-uptake-offline --cases evaluation/evidence/2026-12-27-challenge-uptake/cases.json --output candidate.jsonl
python evaluation/evidence/2026-12-27-challenge-uptake/adaptive.py baseline
python evaluation/evidence/2026-12-27-challenge-uptake/adaptive.py candidate
python -m unittest discover -q
python evaluation/evidence/2026-12-27-challenge-uptake/replay_controls.py
```

Full raw transcripts, hashes, results, regression and unit test output in this directory. 554 tests passed. Next: observe a natural response-contingent request for concrete evidence or an explicit counterexample after dissent; do not answer an unasked question or restart the argument.
Historical replay: 6,698/6,698 exact; one incompatible legacy referent fixture excluded (listed in regression.json).
