# Recover exact authored opinions from ordinary questions (2026-12-27)

Base 851c60c2a9535173a4f5a72f04524e985df0ea99. New opt-in
`hybrid-integrated-opinion-request-offline`. No production or MINIMUS
changes. No new opinions, no model calls.

## Discovery

In a fresh 12-topic exploratory adaptive probe, 7 ordinary requests
required the visitor to rephrase into the canonical wording to get a
known opinion. Examples include asking the Doctor for his thoughts
about an elegant explanation, or asking for his opinion of a pupil
overtaking his teacher. The original bank already contains the answers.
The failure is retrieval, not language capacity.

## Implementation and transfer

`opinion_request(raw)` recognizes four explicit question families
(thoughts, take, permission to ask an opinion, regard) and matches the full
authored title. Only case, whitespace, leading article, and typographic
apostrophe normalization are allowed. No fuzzy matching or broad
keyword inference. A single unquoted question ending in one question mark
is required. The adapter runs only after a zero-call generic repair, so
existing stronger routes are preserved. No new learned preferences,
biography, authorization or task state. The exact existing card text
is delivered, its one-turn acknowledgment custody initialized and
its existing followup budget restored like the canonical route.

For MINIMUS Expression, use the question classifier and pre-indexed
unique normalized title table (500 entries here). Do not normalize
away negation, modifiers, punctuation inside a title or other
subjects. Keep the pending question and visitor ownership rules.
Reuse the card, not a second copy of its speech. The Python module
pach_opinion_request.py is the reference, test_pach_opinion_request.py
contains all-title and runtime controls. C99 cost/size and actual
native transfer are still unqualified.

The ChatScript Tutorial pp. 7-8 demonstrates alternate patterns reusing
the same output and the importance of exact versus canonical matching
(https://chatscript.sourceforge.net/Documentation/ChatScript_Tutorial.pdf#page=7).
We adapt the reuse principle with exact title binding and no donor data.
Edith B. Ordway, The Etiquette of To-day, Chapter IV, Art of Conversation,
describes staying with the relevant subject and permitting the other
speaker a turn (https://www.gutenberg.org/cache/epub/22417/pg22417-images.html).
We borrow relevance, not the period's social hierarchies. This is not
film-dialogue evidence.

## Actual evidence

Inputs and adaptive policy were frozen and hashed before coding.
95 visits, 256 turns per matched arm, 80 requested titles (4 per each of
20 opinion groups) plus 15 adverse/direct control visits. Correct exact
authored first response 1/80 to 80/80; generic repairs 170 to 12,
including 79 newly retrieved cards and 79 now-understood acknowledgments.
98 complete turn/trace records identical excluding mode/time;
16 complete visits unchanged (all 15 controls and one already-matched
positive). All target questions matched precisely, not just by route.
8 adaptive visits, 32 turns per arm, four generic repairs to one. The
remaining candidate repair is a second consecutive greeting generated
by the frozen adaptive policy after an early successful acknowledgment.
We did not retune that policy.

An additional exhaustive coverage audit across all 500 known titles
and four wrappers (2,000 actual fresh visitor turns per arm, no model
calls) improved exact authored replies from 108/2,000 to 1,997/2,000.
Three pre-existing semantic-alias collisions remain: the exact title
about naming a discovery for a sponsor returns the neighboring patron
credit card instead. These three are retained in sweep.json; the
candidate intentionally does not supersede already-admitted semantic
routes. The next experiment should compare exact-title precedence
against semantic alias matching, with explicit safety/stronger-route
controls. All-title unit tests verify 2,000 classifier mappings but
must not be confused with the 1,997 actual exact responses.

Independent human fidelity and fresh 120-turn adaptive qualification,
runtime performance comparison, native C99 transfer and release gates
are not demonstrated. Coverage of authored titles is not free dialogue.

## Reproduction

From repository root:
```
D=evaluation/evidence/2026-12-27-opinion-request
sha256sum -c "$D/freeze.sha256"
python evaluation/pach_visit.py --mode hybrid-integrated-opinion-acknowledgment-offline --cases "$D/cases.json" --output baseline.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-opinion-request-offline --cases "$D/cases.json" --output candidate.jsonl
python "$D/adaptive.py" baseline
python "$D/adaptive.py" candidate
python "$D/sweep.py"
python -m unittest discover -q
python "$D/replay_controls.py"
```
Raw discovery, matched and adaptive transcripts in transcripts.zip;
extract and verify each hash from raw.sha256. Sweep output is aggregated
by group and records all candidate misses.

Regression result: 539 tests passed; 6,257/6,257 historical turn/trace
records identical, excluding the previously nonconforming fixture
identified in historical.json. 434 selected base blobs independently
verified before edits.
