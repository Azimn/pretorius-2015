# Exact visitor replay, December 7, 2026

Evidence: user-supplied Pretorius-100-Conversation-Evidence(1).zip. Input fingerprint: 1031aabe1e1cf80d1bd28e4d556d961250136b06ee34a8ab6f605c60831178b9. 100 fresh RecollectionVisit instances, ten turns each, no host timer, 0 runtime model calls. Source snapshot bc886c8cd0b6a5694df878ac972b117a0b8d5095 from GitHub Actions 47943054320.

| Cohort | Original repairs | Reconciled main | Local tested patch |
|---|---:|---:|---:|
| Modern | 458 | 457 | 450 |
| Victorian | 420 | 420 | 414 |
| All | 878 | 877 | 864 |

Only 2 spoken responses differed from the original on unmodified main. Local patched runtime changed 40 responses, including 14 repair-to-nonrepair changes compared with original and one former identity refusal corrected to an honest taste answer. 23/100 all-repair visits remain and every visit still has a repair streak above two. 473 local tests passed. No new human or independent relevance scores. These are exact-input regressions, not new adaptive interviews. The 8.9% full relevance baseline must not be promoted based on route counts. Implemented bounded compound reading replies, taste scope, practical permission idioms and additional departure cues. Prioritize existing opinion and narrative access across unfamiliar syntax next.

Reproduce: python evaluation/replay_visitor100.py /path/to/evidence.zip matched.jsonl
