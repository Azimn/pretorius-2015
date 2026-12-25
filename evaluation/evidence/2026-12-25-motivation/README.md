# Motivation answer qualification, 2026-12-25

Parent: c5a123df0d938afefbf31eb6ed1107f3ff5b1702. Candidate mode
`hybrid-integrated-motivation-offline`. Reusable interface:
`pach_motivation.MotivationVisit(Individual(), visitor).turn(text)`.
The returned trace retains the actual visitor statement, originating
disclosure, delivered question, answer kind, and verified_fact=false.
No persistent fact write, model call, default or production change.

Problem: the prior missed-answer repair asks the visitor to repeat an
answer that could have been understood initially. Extend the already
bound question slot with four narrow semantic classes: presswork,
gift of painting materials, long evenings, and landscape interest.
The existing slot admits only a matching, immediately adjacent
statement and only overrides a zero-call repair. Reopened slots
keep the same classes. No open-world implication or guess.

Period primary sources actually inspected: Thomas MacKellar,
[The American Printer](https://www.gutenberg.org/files/56817/56817-h/56817-h.htm),
presswork/pulling and uniformity of impressions; John Ruskin,
[Lectures on Art (1870)](https://www.gutenberg.org/cache/epub/19164/pg19164-images.html),
lecture I sections 24–25, landscape as an object of attentive study.
The speech is entirely new authored material, not a quotation or film
canon. Reuses the contextual answer/rejoinder transfer already reviewed
from Wilcox ChatScript 13.4 in the previous cycle.

29 development fixtures frozen before code, SHA-256
492affa08f0969668b24331e81dbc092fa898dea417603753366fae6f5409a0e.
74 paired actual CLI turns: 12 repair-to-answer changes, 61 identical
reply texts, one subsequent generic repair variant. Eight binding
mutations refused; quote, question, negative, wrong-domain, compound,
detour and stale question controls preserved.
298 full tests passed, parent 296. No model calls.

Historical replay: 1223 prior actual CLI turns, 1190 exact normalized
records, 33 changes exclusively in the immediately prior missed-answer
fixture: 14 initial answers that now resolve directly, seven no-longer-
applicable explicit correction acknowledgments, four scripted retries
now out of context, and eight later generic repair/trace variations.
See full delta records rather than treating that frozen continuation
as a fresh adaptive visit. All other historical fixtures unchanged.
One earlier non-CLI fixture excluded.

Six additional author-aware, response-contingent visits: first answers
handled 0/6 parent versus 5/6 candidate. Both complete 6/6 known retries
or direct responses, but candidate uses 20 actual turns versus 30.
The unfamiliar oil-smell answer still fails and correctly uses the
existing repair then known retry. These are development probes, not
blinded human voice ratings or broad acceptance. Next: conversational
follow-through after a correctly understood answer, including sensory
motivations and genuine new questions without inventing visitor facts.

Raw JSONL split into ordered shards. Replay with
`python evaluation/pach_visit.py --mode <mode> --cases <cases.json> --output <new-file>`;
`python evaluation/evidence/2026-12-25-motivation/replay_controls.py`;
`PYTHONPATH=. python evaluation/evidence/2026-12-25-motivation/adaptive.py`.
