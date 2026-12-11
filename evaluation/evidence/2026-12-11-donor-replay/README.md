# Same conversations, eight offline configurations

December 11, 2026. A tested comparison, not a runtime patch. The inputs are
exactly the 40 archived prompts (four fixed ten-turn conversations, fresh
state per visit). Replayed both the daily experiment at parent
`9105af05670cf88552cd8bd7c9ce07511eeaa4ec` and the documented main default at
`ce85356e785ed6375ded632e6a7754957809db1b`. Both made zero model calls.
Aligned every input and turn to unchanged historical executions of Harry,
PyBot, and the four PersonaChat retrieval arms. No new donor weights, source,
or dialogue were installed. 274 unit tests passed on the daily checkout.

| Configuration | Exact immediate repeats / 36 | Any earlier repeat in visit / 40 | Unique replies / 40 | Repair route / 40 |
|---|---:|---:|---:|---:|
| Daily Pretorius | 0 | 28 | 3 | 40 |
| Main default Pretorius | 0 | 16 | 7 | 39 |
| Harry | 1 | 1 | 15 | n/a |
| PyBot | 0 | 2 | 36 | n/a |
| TF-IDF, current | 0 | 0 | 40 | n/a |
| TF-IDF, history | 2 | 2 | 31 | n/a |
| StarSpace, current | 0 | 0 | 40 | n/a |
| StarSpace, history | 24 | 26 | 14 | n/a |

Pretorius can have **zero back-to-back repeats and fail every turn** because
the daily branch cycles its stock questions. Main has more wording but only
one turn that left its repair route, a thin acknowledgment of the smaller loaf.
Harry also reuses an unrelated childhood routine across encounters despite
its near-zero repeat count *within* an encounter. In the archived learned
history arm the bread scenario prompted the same irrelevant reply ten times.
These are exact text measures, not naturalness or character ratings. The six
donor configurations do not use comparable route labels.

## Checked transcript examples

- Wet shoes (visit 0, turn 5): PyBot offered relevant drying advice, though it
  missed that the visitor was explaining a change of plans. That turn is
  useful evidence of current-clause recognition, not conversational continuity.
- “I might go after lunch instead” (0, 9): none of eight kept the postponed
  walk as the referent. PyBot offered a dessert recipe; learned-current
  StarSpace switched to a restaurant. The well-formed language obscures the
  wrong subject.
- “Would that make sense to you?” (1, 6): none evaluated the neighbor's
  cooler-oven suggestion. The words alone do not identify the proposition.
- The old umbrella joke (2, 6): PyBot detected a joke but told a different
  joke, while the visitor was recounting a shared memory. Reply variety is
  not uptake.
- “Actually, I mean that plans help me get started” (3, 4): none visibly
  revised their understanding of the visitor's view. A correction needs to
  alter the next conversational move before surface realization.
- “It must have been there for months” (3, 9): none followed the newly
  introduced coin. PyBot echoed the words but asked how often it happened,
  treating a duration as recurrence.

This was an author-aware spot review, not an aggregate quality ranking,
adaptive conversation, or human or film qualification. Do not port a whole
donor from the strength of a single response. The next experiment should
keep the current response bank fixed and first supply the intended referent
to the selector. If an appropriate response becomes reachable, work on
reference resolution; if none exists, repair the response inventory or
policy. Log top candidates before and after filtering. In learned retrieval,
ablate raw bot replies from the same history-trained weights separately
from excluding already-spoken IDs; the published current/history arms have
different weights and do not isolate self-feedback. A valid result should
answer the same thing the visitor meant, not merely say something new.

## Reproduce

The donor outputs remain in the original [Harry job](https://github.com/Azimn/pretorius-2015/actions/runs/48402590134/job/148656060272),
[PyBot job](https://github.com/Azimn/pretorius-2015/actions/runs/48428059610/job/148746922675), and
[StarSpace job](https://github.com/Azimn/pretorius-2015/actions/runs/48565706269/job/149219749948).
Run `compare.py` with those logs, followed by uncompressed `daily.jsonl.gz`
and `main.jsonl.gz` as JSONL. It checks all 320 rows and refuses misalignment.
To regenerate the two Pretorius streams, use `evaluation/pach_visit.py` at
the two SHAs above with the same `--cases` file and distinct output paths.
Set `--mode hybrid-integrated-acoustic-correction-offline` on daily;
omit `--mode` on main to use its documented default.
