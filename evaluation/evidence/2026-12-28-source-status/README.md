# Source custody in a reopened scientific inquiry

2026-12-28 UTC. Parent 35c2cce392d1676a972caa786069420c1edcfe3e. All 625 required source and fixture blobs checked against the parent tree. This is an opt-in Python donor candidate, not native C99 integration or release qualification.

## Failure and implementation
After a scientific opinion was conditionally reassessed or reserved, a visitor could ask whether the Doctor had seen the thing himself, whether the finding was established, or whether he was relying on their testimony. The previous runtime treated all three as generic repair, even when it had explicitly distinguished the report from observation. This matters to MINIMUS Expression: the owner of an observation must not silently change through conversation.

`pach_source_status.py` exports `source_reply(text, kind)` and `SourceStatusVisit`. The latter binds the immediate delivered assessment or its validated single restatement to its specific visitor, reported finding, reopen request, optional acknowledgment and unresolved closure. It revalidates the full chain on use, requires parent repair and zero calls, and consumes the opportunity once. Three anchored questions are answered with original lines separating a reported positive/counterfinding from an unresolved inquiry. No claim is upgraded to verified experience and no beliefs, commitments or world state are changed. A quote, negation, other topic, compound demand, interruption or cross-visitor carryover cannot activate it.

Example after a reported observation:
Visitor: Did you see that yourself?
Previous: Which part do you want my opinion on?
Candidate: No. I have your account of the inquiry, not the thing before my eyes.

After a reported inconclusive inquiry, the answer to whether anything is established explicitly preserves the lack of a finding.

## Execution
Frozen 516 synthetic cases, 8,766 matched turns in each arm, all actual offline runtime responses. Repairs 1,254 to 1,038: 216 replaced, including 108 observation questions, 54 establishment questions and 54 testimony questions. 8,496 trace/reply rows exact; remaining 54 changed only generic repair wording after a second source question, which still fails and is not credited. The same 8,766 inputs/replies were reproduced through the actual CLI. Six adaptive visits, 18 to 6 repairs under a transparent scripted branch (not an independent human evaluation). All 618 tests passed, historical 30,257 replay rows exact, one non-dictionary fixture skipped. Zero model calls on matched replay. No latency claim. No new independent voice judgment.

All transcripts are archived in the numbered zip parts. Concatenate in filename order and verify with raw.sha256; unzip and verify individual JSONL checksums. Run from checkout:
```
python -m unittest discover
python evaluation/evidence/2026-12-28-source-status/replay.py candidate
python -m evaluation.pach_visit --mode hybrid-integrated-source-status-offline --cases evaluation/evidence/2026-12-28-source-status/cases.json --output /tmp/source-status-cli.jsonl
```

## Independent sources and transfer
Bruce Wilcox, [Fresh Perspectives/ChatScript presentation, pp. 7-8](https://www.chatbots.org/images/white_papers/bruce_wilcox_-_google_talk_-_chatscript.pdf): locally reachable nested rejoinders rather than globally available topical keywords; adapted as a one-use actor-specific delivered-turn binding. John Stuart Mill, [A System of Logic, 7th ed., vol. I (1868)](https://dev.gutenberg.org/cache/epub/35420/pg35420-images.html): distinguishes direct observation from inference; supports the original authored distinction between testimony and established observation. These are design references, not imported text/code; the previous cycle conducted donor/license calibration and film cue-sheet review. No film playback in this wake.

For MINIMUS, carry the typed actor, delivered receipt IDs, source type, conclusion status and expiry/consume flag outside the renderer. Call only after local evidence validation, allow competing actions/questions to win, and never mark the visitor's report as Sensus-verified. Use the existing native state authority. Next useful donor increment is a factually grounded second question or fresh observation after source clarification, not indefinite repetition. Native integration, independent held-out adaptive voice/relevance qualification and production remain open.
