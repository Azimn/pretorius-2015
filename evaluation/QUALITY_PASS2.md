# Conversational quality pass 2

Baseline: merged main `7440e027109ac6dd901f61c6dcf6577f77bec748`, exact source packaging artifact 16179913899. This development pass prioritizes actual answers and continuation over architecture or rule-count targets. Existing ALICE/Rosie-inspired normalization and character repertoire remain authoritative; no donor corpus redistribution, runtime LLM, or new cognitive subsystem.

Changes: 81 reviewed public judgment and reaction cards with original answers and reasons; 18 specific public rejoinders; completion of independently answerable omitted questions on ordinary habit routes; reuse of exact previously spoken public repertoire; whole-turn relation recognition; two reusable narrative sequences for recurring customs and object provenance. Existing private, trust, identity and refusal routes retain precedence. Context requires an actual preceding licensed response, clears on unrelated speech, and does not write visitor claims into character beliefs. No unknown personal history is fabricated to answer an autobiographical question. Some principled answers remain incomplete where no specific recollection is available.

## Exact 100-visitor development regression

Frozen input SHA-256: `1031aabe1e1cf80d1bd28e4d556d961250136b06ee34a8ab6f605c60831178b9`. All 1,000 turns from 100 fresh visits ran locally with zero model calls. No modified input or adaptive regeneration. The candidate reduces repair routes by 74 versus merged PR14 (9.3% relative), and by 160 versus the original frozen replay. All 521 local unit tests passed, including eight new regression methods. Reconciled with concurrent main `585d28019fbb33422c9e8699278f6724e40dd365` (source artifact 16185128183): the optional response competition mode is preserved, all 524 tests passed, and all 1,000 default spoken replies and route assignments were identical to the first tested candidate.

| Cohort | Turns | PR14 repairs | Candidate repairs |
|---|---:|---:|---:|
| Modern | 500 | 408 | 369 |
| Victorian | 500 | 384 | 349 |
| Total | 1000 | 792 | 718 |

Completely repair-only visits: 4 to 0. Visits with a repair streak longer than two: 98 to 89. 75 turns used quality_public; 9 quality_completion (previously overlooked questions in otherwise successful turns). Of these 84 turns, 40 had all clauses matched and 44 had an unhandled clause. This is structural coverage, NOT human relevance grading. Some unmatched clauses are merely conversational framing, while others are important content. The frozen inputs were used for development; they cannot independently demonstrate generalization. 431 replies changed versus the original frozen transcript, including differences in repair cycling.

## Direct conversational review

The two additional fixed sets contain 18 four-turn visits (72 turns), written for this development pass. The first 12 visits (48 turns) are targeted probes of public positions, follow-through, and two initially failing narrative sequences; the latter two were used to develop the sequence grammar. The second set (six visits, 24 turns) includes two new-referent transfer checks and four unstructured challenge visits. Minor wording changes after reviewing the transfer output make this a development assessment too, not an independent held-out study. The frozen corpus is separate from both sets. The outputs and explicit per-turn grades in `quality_probe_grades.tsv` are unblinded author judgments, not human-subject or blinded qualification data. Full means the reply substantively addresses the principal communicative move; partial means it is relevant but incomplete or misses important material; miss means it does not engage the move. An unresolved repair counts as a miss. No claim about perceived human likeness follows from these counts.

| Set | Turns | Baseline full / partial / miss | Candidate full / partial / miss |
|---|---:|---:|---:|
| Targeted development | 48 | 2 / 3 / 43 | 36 / 3 / 9 |
| Transfer and unstructured challenge | 24 | 0 / 2 / 22 | 8 / 0 / 16 |

The two transfer visits sustain four turns each using unfamiliar referents. All four more open-ended transfer visits still fail. This is the primary remaining performance problem, not a lack of rules. Character voice review is qualitative: original public responses maintain an independent, occasionally sardonic position and do not turn into an obedient assistant. Voice has not been independently scored or validated. Repetition, context loss on an intervening failed turn, indirect social intent, practical ordinary conversation, and entirely novel multi-event narration remain limitations. The goal is substantive sustained exchange, not fewer logged repairs at any cost.

## Reproduction

`python -m unittest discover -q`

`python evaluation/replay_visitor100.py /path/to/Pretorius-100-Conversation-Evidence.zip matched.jsonl`

`python evaluation/run_quality_probes.py evaluation/quality_fresh_probes.json fresh.jsonl`

`python evaluation/run_quality_probes.py evaluation/quality_transfer_probes.json transfer.jsonl`

Do not commit the user-supplied evaluation archive or its full outputs to the public repo. The two new synthetic probe sets and graded results are included. The matched 1,000-turn output is delivered separately.
