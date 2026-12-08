# Spontaneous narration: fixed visitor replay

The canonical RecollectionVisit now attempts compositional narrative interpretation only after the established character, authority, biography, and public grounding routes have failed. All new subject slots remain visitor-reported, session-local and unverified. Relations include action/outcome, competing explanations, hypotheses versus observations, expectation conflict, conditional recurrence, reported questions, requests, claims and judgments, attributed motives, scoped willingness, pressure, and encounters. Open noun slots accept unfamiliar objects without echoing arbitrary visitor strings. Actual preceding speech licenses follow-ups. Ambiguous or unsupported structures still abstain.

Local verification: 500/500 unittest tests pass. Four new test methods exercise unfamiliar object substitutions, clause boundaries, 11 distinct relation probes, negative controls, context expiry and authoritative identity guards. No runtime model calls.

Frozen original input SHA-256: 1031aabe1e1cf80d1bd28e4d556d961250136b06ee34a8ab6f605c60831178b9.

| Cohort | Turns | Original repairs | Prior PR12 repairs | Narration candidate |
|---|---:|---:|---:|---:|
| Modern | 500 | 458 | 447 | 438 |
| Victorian | 500 | 420 | 414 | 410 |
| All | 1000 | 878 | 861 | 848 |

13 additional turns used narrative grounding; 15 visits remained entirely repair-based, down from 21. All 100 visits still had long repair streaks. 160 changed replies vs the original baseline, not 160 demonstrated successes: repair-cycle differences contribute. The grammar was developed with access to this corpus and the replay is a development regression, not a held-out qualification or independent relevance rating. General discourse, unrestricted parsing, questions embedded in narration, and longer multi-event continuity remain incomplete. Do not claim comprehensive language understanding.

Reproduce: python -m unittest -q; python evaluation/replay_visitor100.py /path/to/original-evidence.zip matched.jsonl
