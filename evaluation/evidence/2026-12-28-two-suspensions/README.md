# Earlier of two explicitly suspended inquiries
2026-12-28 | development-only MINIMUS Expression donor | parent e84fb4b35218d87922300090ebd84ab41a81ff44

## Observed defect and bounded change
The existing single-receipt reentry donor recovered the latest inquiry, but after two separately completed and explicitly released testimony discussions, a request for the earlier one received a generic repair. Example: sponsor attribution followed by an obedient experiment; asking to revisit sponsorship received “Which part do you want my opinion on?” The old reply did not recover the earlier reported source-dependence or dispute basis.

Opt-in `TwoSuspensionsVisit` in `pach_two_suspensions.py` (CLI `hybrid-integrated-two-suspensions-offline`) keeps an earlier valid suspension plus a contiguous actor-bound receipt span. The second discussion must independently produce its own validated suspension, with a different topic and later testimony. The retained span is limited to 32 turns and only admitted zero-call, fully handled existing routes. The earlier return must be explicitly named, currently missed by the baseline, and the exact prior receipt and both complete source chains must still validate. Unknown moves, unhandled clauses, mismatched history, actor changes, expiry and other returns invalidate the earlier record. The selected return consumes both slots; an immediately following exact verification question can distinguish return from verified evidence once. No durable memory, assent, fact, opinion, action or commitment changes. This is deliberately not a general stack; it cannot restore an arbitrarily old inquiry or simultaneously keep both after a return.

Reference: [Wilcox, Suzette, topics and rejoinders](https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md#design-issue-topics), inspected actual 2026-12-28 text, describes stacking topics and recovering prior topic on exhaustion. Here we use bounded explicit selection instead of automatically resurfacing a topic; nothing copied. [Jevons, The Principles of Science, pp. 350–352 and 522–524](https://www.gutenberg.org/files/74864/74864-h/74864-h.htm), 1883 edition, explains controlled correction of observation and distinguishes descriptive hypotheses from verified explanations. The adaptation preserves reported observation/interpretation as an unresolved inquiry rather than evidence.

## Actual matched execution
Frozen 72 author-aware development visits, 3,552 turns per arm, 3,504 exact response/trace rows, 36 generic repairs replaced (24 earlier returns and 12 immediately following status questions), 12 generic repeat-repair wording shifts due to altered prior responses. 48 negative/latest/expiry visits unchanged. 3,552 CLI parity rows; no model calls. Six newly recombined response-contingent visits selected from actual release receipts, 0/6 baseline vs 6/6 candidate completed earlier return plus status follow-up. These are author-aware scripted recombinations, not independent human or held-out character ratings.

Example after: “Ah, the earlier question. If they came from one source, two accounts are no substitute for a second observation. We were concerned with their explanations of the observation. Neither account has been established.” The next verification responds that returning to earlier testimony does not establish its truth.

## Reproduce
From repository root; use Python standard library:
```sh
p=evaluation/evidence/2026-12-28-two-suspensions
(cd "$p"; sha256sum -c freeze.sha256)
python "$p/replay.py" baseline > "$p/before.jsonl"
python "$p/replay.py" candidate > "$p/after.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-two-suspensions-offline --cases "$p/cases.json" --output "$p/cli.jsonl"
python "$p/adaptive.py" > "$p/adaptive-results.jsonl"
python "$p/compare.py"
python "$p/replay_controls.py" > "$p/historical-metrics.json"
python -m unittest discover
```

Exact raw traces are archived in the private recovery package; metrics are checked against them by compare.py. Candidate never invokes a model, native C99 integration, live human or film playback; independent film voice/relevance and production gates remain open. No changes to main, integration or MINIMUS. Next concrete experiment: test a third explicitly named topic only if actor-local bounded custody supports it; otherwise use another observed ordinary conversation gap (not a generic stack redesign).

Full isolated regression: 668 tests passed. The earlier source archive omitted the canonical event JSONL (two archive-dependent tests errored during the first run). Recovered the exact original blob 718dcc2d5ba4feccdef1690d447edfcebaa9bfb5 from the pinned parent, then reran the complete suite successfully. No original canonical file was edited.

The four .jsonl.gz blobs contain the actual before, after, CLI and response-contingent traces; decompress in a disposable checkout to reproduce comparison without rerunning.

Historical replay: 128,262 prior string-input rows remained identical, including trace fields except elapsed timing. One non-dictionary fixture (2026-12-12-referent-probe/probes.json) is explicitly excluded by this replay loader; it is not claimed as replayed. The strengthened targeted test additionally validates the earlier two axes against the actual first suspension receipt (three focused tests passed). See historical-metrics.json and the unit/targeted logs.
