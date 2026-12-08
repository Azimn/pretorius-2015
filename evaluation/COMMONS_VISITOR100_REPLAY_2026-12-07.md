# Commons grounding exact visitor replay

Candidate: c4171cf61e8b8a825046c81d8033d06d955a49ea (merged by PR #11). Source archive Actions run 47993538190, artifact 16136524603. Executed locally from that archive. Original user-supplied evidence: Pretorius-100-Conversation-Evidence(1).zip. Verified input SHA-256: 1031aabe1e1cf80d1bd28e4d556d961250136b06ee34a8ab6f605c60831178b9.

| Cohort | Turns | Original repairs | Candidate repairs |
|---|---:|---:|---:|
| Modern | 500 | 458 | 450 |
| Victorian | 500 | 420 | 414 |
| All | 1000 | 878 | 864 |

100 distinct fresh visitors, ten turns each, zero runtime model calls. 40 changed spoken replies versus original baseline; 23 entirely repair-only visits, all 100 had repair streaks exceeding two. Routes: habit 121, repair 864, conversation_access 5, opinion500 1, observation 7, individual 1, correction_repair 1. No grounded_public route was reached. The candidate repair count is unchanged from the earlier patched runtime, so the Commons expansion has not demonstrated improvement on the frozen corpus. It does expand controlled access: 3996/4000 synthetic opinion envelopes retrieved their authored card; four correctly abstained under the existing guard. All 493 local unit tests passed; all 11 GitHub workflow runs for candidate succeeded.

Run: python evaluation/replay_visitor100.py /path/to/original-evidence.zip matched.jsonl

This is fixed-input replay, not fresh adaptive conversation or newly scored relevance. Retain original grades as baseline only. Do not equate nonrepair routes with relevant answers. Unseen narratives, compound turns, indirect intent, and referent persistence remain major limitations. Full corpus was not committed because the supplied archive need not be made public.
