# Donor-informed conversational repair, first quality pass

Reviewed the user-supplied alice_rules(1).zip and rosie(1).zip archives directly. All AIML XML files parsed successfully. Raw categories, not distinct behavior counts:

| Source | Categories | Wildcard pattern | Direct SRAI template child | That constraint |
|---|---:|---:|---:|---:|
| ALICE | 98794 | 26591 | 30372 | 1553 |
| Rosie | 12394 | 9487 | 5592 | 82 |

Rosie reductions_update.aiml and reductions1/2.aiml and ALICE reduction1/2.safe.aiml contain interrogative reductions, clarification prefixes, closure, and polite requests. ALICE default.aiml and Rosie default.aiml contain wildcard social and preference response families. We used those design techniques to write original Pretorius-specific speech and bounded patterns; we did not transplant donor replies or copy complete corpora into this public repository. ALICE headers refer to GPL; Rosie includes GPLv3 LICENSE and LGPL references in file headers. Donor redistribution/compatibility is not settled by this work.

A first experiment with loose two-cue retrieval of existing opinion cards reduced repairs to 815 but produced several adjacent rather than direct answers. Those mappings were removed and replaced by explicit answer families. Final implementation: one-pass bounded interrogative normalization, social permission/release/privacy/parting, public opinions and tastes, clause-by-clause recognition, nonrepetition, explicit coverage and partial-turn accounting. Existing character and authority routes always have precedence.

## Exact frozen development replay
Candidate uses main 1d11c9f0dfc8d8b54ec661ed0cae2ad5bc46e14d, including concurrent initiative changes. Input SHA-256 1031aabe1e1cf80d1bd28e4d556d961250136b06ee34a8ab6f605c60831178b9.

| Cohort | Turns | Merged PR13 repairs | Final candidate repairs |
|---|---:|---:|---:|
| Modern | 500 | 438 | 408 |
| Victorian | 500 | 410 | 384 |
| All | 1000 | 848 | 792 |

57 donor_pragmatic turns: 33 with all recognized clauses covered by the matcher, 24 explicitly partial. One previous conversation_access route no longer reached after changed history. Entirely repair-based visits fall from 15 to 4; visits with repair streak longer than two fall from 100 to 98. Zero runtime model calls. 513 local unit tests passed, including four new test methods. Source artifact baseline: run packaging artifact 16139751417.

Important: these are routing and coverage statistics, not independently judged relevance. Some personal-history questions still receive principled answers rather than a specific recollection. Many patterns were derived from the development corpus, so this is not held-out evidence. The repair rate remains unacceptable. Next work: inspect partial responses and obtain fresh conversational evaluations. Do not claim qualification or generate replies solely to avoid a repair metric.
