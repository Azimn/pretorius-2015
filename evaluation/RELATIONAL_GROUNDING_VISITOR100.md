# Relational grounding replay

Frozen visitor evidence SHA-256: `1031aabe1e1cf80d1bd28e4d556d961250136b06ee34a8ab6f605c60831178b9`.

Executed all 100 visits, 1,000 turns, zero model calls. The locally tested runtime and committed runtime file blobs match; the regression test file differs only by an extra blank line. All 496 local unit tests passed.

| Cohort | Turns | Original repairs | PR 11 repairs | Relational candidate repairs |
|---|---:|---:|---:|---:|
| Modern | 500 | 458 | 450 | 447 |
| Victorian | 500 | 420 | 414 | 414 |
| All | 1000 | 878 | 864 | 861 |

Three turns now take the grounded_public route: M25 turn 2 (evidence medium), M25 turn 4 (shared referent and proof of function), M26 turn 2 (controlled comparison). 57 replies changed from the original frozen transcript; 21 visits remain entirely repair-based and every visit still contains a long repair streak. The recovered route count is not an independent conversational relevance rating. New rules were developed after inspecting this frozen evaluation, so the replay is a regression check, not held-out evidence of generalization.

The cross-domain grammar preserves source attribution, checks shared referents, and declines unrelated outcomes; it is bounded, not unrestricted natural-language understanding. Continue with genuinely held-out conversational visits and broader interpretation of spontaneous narration.
