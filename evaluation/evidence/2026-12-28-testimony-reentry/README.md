# Reentering a suspended two-axis testimony discussion
2026-12-28; isolated opt-in donor development only. Baseline 25ef339f13d42e4edc1ba014c0ead227d6cbb8b2, tree b886fb72cc163844badc04aae4fe421647d44136, prior exact-source archive (726 selected blobs previously verified); pach_testimony_release.py matched Git blob 6f2466a719df724a229dd03ceb67f60f8d2c7a48. Main and parallel integration ref unchanged at start. Not a new memory architecture, film canon, or durable belief change.
## Source-grounded design
- [Grosz & Sidner, Attention, Intentions, and the Structure of Discourse (1986)](https://aclanthology.org/J86-3001/), particularly attention/focus spaces and interruptions; distinguish active topic from purpose and previous segment. Here a scoped one-slot resumable conversational inquiry borrows the separation, not their full focus stack or code. Do not interrupt a successful independent topic to recite old evidence.
- [Mill, A System of Logic, vol II, seventh edition 1868](https://www.gutenberg.org/files/35421/35421-h/35421-h.htm), discussion of insufficient evidence, disbelief and suspended judgment. Setting a question aside does not establish or refute a visitor's report. Reopening it likewise is not new evidence. Original dialogue written for the character; no source text lifted. Prior PARRY/Wilcox/AIML calibration retained in parent release report; no new audiovisual or human voice judgment.
## Observed defect and executable repair
The baseline can explicitly leave a testimony discussion unsettled, then answer a new ordinary opinion. Returning to the old inquiry produces generic repair even when the visitor names it. A previously implemented inspection-return route is not evidence that this two-axis release survives.
New `pach_testimony_reentry.TestimonyReentryVisit(Individual(), actor).turn(text)`, opt-in CLI `hybrid-integrated-testimony-reentry-offline`. One actor-local release receipt stores exact delivered pair, validated original inquiry topic, intervening optional correction and verification chain, and ordinary intervening opinion receipts. Preserve the two most recent reported axes even when one was corrected. Verify each delivered receipt, disallow cross-actor transfer, malformed/tampered or stale history, new testimony or same-topic intervention, expire after eight intervening turns, consume on first attempted reentry. Only exact full-sentence explicit return to named topic, after baseline repair; no unconditional retrieval, no changes to default dialogue, world state, opinion, commitments, evidential resolution or assent. Original response restates conditional inquiry, not verified source independence or correctness.
## Executed comparison
During baseline-only preflight an attempted curiosity-collection pivot produced repair, so we replaced it with a verified ordinary repaired-clock opinion before freezing the matched fixture and before candidate coding. Freeze checksum recorded; no retuning after candidate replay.
288 visits, 6,570 matched public turns per arm, 60 generic repairs replaced (30 direct positive returns and 30 first returns in repeat controls). 30 subsequent repeat repairs vary solely because the baseline previous public reply differs; no second reentry. 6,480 exact rows; all 216 quoted, conditional, wrong-topic, expired, fresh, and no-release visits unchanged. Six out of 36 candidate release stems were already handled by baseline release habits rather than the exact testimony-release route; conservative candidate leaves these unchanged in both arms. All 6,570 actual CLI replies match candidate API. Zero model calls. Distinguish specific repair count from broad responsiveness and character quality.
Example after corrected source relationship, an unrelated gin opinion and explicit return:
Baseline: "Which part do you want my opinion on?"
Candidate: "Very well, let us return to those accounts. If the witnesses observed independently, I should compare their circumstances. We were concerned with their explanations of the observation. Neither account has been established."
Fresh six response-contingent visits: baseline 0/6, candidate 2/6 (two article-variant explicit requests); four alternate indirect phrasings remain repairs in both. Following verification question after either successful reentry still gets repair; later clock opinion still returns normally. No tuning on these fresh failures. No human assessment or actual film playback.
## Reproduce
```sh
D=evaluation/evidence/2026-12-28-testimony-reentry
python "$D/freeze.py"
(cd "$D" && sha256sum -c freeze.sha256)
python "$D/replay.py" baseline >"$D/before.jsonl"
python "$D/replay.py" candidate >"$D/after.jsonl"
python -m evaluation.pach_visit --mode hybrid-integrated-testimony-reentry-offline --cases "$D/cases.json" --output "$D/cli.jsonl"
python "$D/compare.py"
python "$D/adaptive.py"
python -m unittest discover
python "$D/replay_controls.py"
```
Raw archive: concatenate transcripts.zip.part-* to transcripts.zip, unzip and verify raw.sha256. For MINIMUS Expression port: keep actor/source-scope custody and bounded suspended-topic disposition separate from semantic/evidential state. Reuse existing delivered-turn identity, preserve corrections, and invalidate on any uncharacterized interference. Next useful step: independently test ordinary reference recovery and reopened verification in a broader multi-topic dialogue, not a larger list of return keywords. No native C99 integration, promotion, or independent 120-turn gate claimed.

Full regression: 659 unit tests passed (72.346 seconds). Historical replay: 110,479 public turns unchanged, one non-dictionary legacy probes.json skipped explicitly.
