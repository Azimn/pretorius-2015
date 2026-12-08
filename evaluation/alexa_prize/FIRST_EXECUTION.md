# First upstream execution, 2026-12-08

Exact tested candidate: 45496b8a4f85f4e27d704050f8b14882d4db197e. Run: https://github.com/Azimn/pretorius-2015/actions/runs/48100006090

| Probe | Result | Evidence |
|---|---|---|
| Native runtime | 84 paired turns, 56 repair responses each, zero changed replies; native CI job passed | artifact 16185192261 |
| Emora | Installed upstream source version 2.0.5. NATEX 21/24 and current native donor recognition 21/24; same three missed positive forms and zero false positive matches on eight negatives. Actual DialogueFlow reached end after two user turns. | artifact 16184228991 |
| Emora upstream tests | 45 passed, one failed opening_database.json fixture relative-path lookup. Corrected workflow test working directory in follow-up commit; rerun needed. | job 147596466898 |
| Chirpy | Actual isolated PriorityRankingStrategy.rank_responses: WIKI > OPINION > FALLBACK, then FORCE_START OPINION > WIKI > FALLBACK. | artifact 16186160631 |
| WiseMacaw | Actual isolated flowControler: hold retained [0,1], release switched to [1,10], explicit joke selected [5,2]. | artifact 16185822516 |

Emora graph: system "What did you find?", visitor "i found a letter", system "Was it unexpected?", visitor "yes", system "Tell me about it." Final graph state end.

Three jointly missed diagnostic inputs: "Do you have a fondness for music?", "I really ought to be going.", "Are you comfortable with silence?" The test is a small diagnostic of four already specified intent families, not a natural-conversation competition. Both engines used the same pre-matching safety guard. The current matcher remains the baseline. No evidence supports replacing it solely on these results.

The actual upstream component executions succeeded; full Chirpy and WiseMacaw systems have not been run. Neither was imported into the production runtime. The local candidate selection exercise showed no conversational improvement and remains disabled by default. Prioritize broader authoring economy, discourse-state recovery, and fresh adaptive conversation tests before enabling any replacement. Do not promote solely because upstream software runs.
