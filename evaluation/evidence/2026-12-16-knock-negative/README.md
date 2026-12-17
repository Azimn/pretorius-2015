# Adjacent negative result: opt-in MINIMUS Expression donor

Pinned control: abbd785690783316ed761c6fdb71560e8e4b2097. Reuses the existing acoustic-correction mechanism's principle: bind a short correction to the distinction actually raised by the previous reply. No new factual knowledge or quoted film dialogue.

The candidate takes up “There wasn't another knock after it” or “I heard only one knock” only as the immediate next turn after a visitor-reported knock and an actual carpet-result reply. Reply and typed trace acknowledge absence of a second **audible** knock without deciding the source. Nothing declares the echo disproved or writes a world fact.

45 paired turns: two prior repairs resolved; quote, question, compound, wrong modality, uncertainty, missing context and interruption controls unchanged. 360 longstanding matched replies and non-timing traces unchanged; 279 tests passed, zero model calls. The original five-turn cellar sequence now has a substantive reply on all five in the fixed CLI replay; it is an author-aware narrow regression, not human or general conversation qualification. Prior mode remains available.

MINIMUS handoff: pach_knock_report.KnockNegativeVisit(Individual(), visitor).turn(text) returns (reply, trace). Route knock_negative, stage reported_negative, heard_second_knock=false, report.source=visitor_report, cause_confirmed=false. Keep this scoped to the actual visitor and prior output, not synthetic character memory or world authority. Test readback with the report removed, different participant, and unrelated detour before integrating. MINIMUS itself was not changed.

Run from repository root: python evaluation/evidence/2026-12-16-knock-negative/probe.py before, then repeat with after. The script writes the matched JSONL outputs. The CLI case and actual candidate output are included. To reproduce the CLI, run evaluation/pach_visit.py with --mode hybrid-integrated-knock-negative-offline, --cases pointing to cli-case.json and --output pointing to a new file.
