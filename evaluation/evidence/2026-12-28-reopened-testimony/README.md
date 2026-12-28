# Reopened testimony: verification and evidential threshold
Dec 28 2026, 4 PM CT. Pretorius 2015 isolated donor branch for MINIMUS Expression.
Baseline 48135033b2e79eaf95f4038b06605916794684a1 tree 83039611f42cafe5bf5c877c2ba57e462859f04a; exact selected source recovery from previous 734-file archive, reentry module blob 7993030298df4e8a1172af2ea59e1e109937eac0 verified against current remote head. Main 853b84dee286e708c7080e04e2ff82b157ed8685 and integration 5a0ada73cb7adb5709e697c33a7f334586f6010c remain untouched.
## Hypothesis and implementation
Prior fresh visit showed a successful resumed inquiry followed immediately by a generic repair to the ordinary verification question. A returned discourse purpose is not a settled one. Reuse the existing testimony reentry receipt and evidence-threshold resource rather than introducing another topic dictionary. Grosz/Sidner's distinction between attention and intention informs this bounded continuation (https://aclanthology.org/J86-3001/); Jevons, The Principles of Science, 1883 stereotyped edition (https://www.gutenberg.org/files/74864/74864-h/74864-h.htm) treats hypothesis testing against observation as a means of learning even on refutation. No imported passages, no film viewing, no claim that this recreates either source's mechanism.
New opt-in ReopenedTestimonyVisit extends TestimonyReentryVisit. Exact actor-local delivered chain, unchanged corrected source relation and dispute basis, intervening receipts and reentry wording must validate. Only adjacent verification or previously authored domain-specific evidential threshold questions may replace an offline repair. Verification does not upgrade evidence; only one adjacent threshold may follow it. Threshold includes condition appropriate to the reported relation and existing topic-specific criterion, not a promise to perform a test. Other turns invalidate. No world, opinion, source, assent, commitment, or epistemic mutations. No persistent context outside a visit.
## Actual results
Frozen 252 visits from all 36 earlier stems, seven conditions (verify then threshold, direct threshold, repeat verification, reported quote, intervening topic, conditional statement, no reentry). Freeze and complete baseline executed before candidate implementation. 6,642 matched turns per arm, CLI replies identical to candidate API for all 6,642. 120 generic repairs replaced: 60 verification, 60 threshold. 60 subsequent repeat repair rows vary in generic wording; no duplicated verification or threshold. 6,462 exact rows. All negative visits unchanged. Six of 36 earlier stems already had no genuine reentry; remain outside this candidate. Zero model calls.
Example:
Visitor: Have you established which account is correct?
Baseline: Which part do you want my opinion on?
Candidate: No. Returning to a question is not the same as answering it. We have testimony to examine, not a finding.
Visitor: What would count as proof?
Candidate: I should want an observation not derived from the same account. The observer's dated notes must connect the movement of the needle to its interpretation. The date of the payment is immaterial.
Fresh response-contingent probes: 3/6 first followups handled by candidate, 0/6 baseline. Three alternate phrasings remained repairs, including a stem with no reentry. Two successful direct threshold replies still fail subsequent verification; later unrelated repaired-clock opinion succeeded in all visits. No retuning on adaptive failures. Not a human quality result or evidence of broad generalization.
## Reproduction and handoff
```sh
D=evaluation/evidence/2026-12-28-reopened-testimony
python "$D/freeze.py"
(cd "$D" && sha256sum -c freeze.sha256)
python "$D/replay.py" baseline >"$D/before.jsonl"
python "$D/replay.py" candidate >"$D/after.jsonl"
python -m evaluation.pach_visit --mode hybrid-integrated-reopened-testimony-offline --cases "$D/cases.json" --output "$D/cli.jsonl"
python "$D/compare.py"
python "$D/adaptive.py"
python -m unittest discover
python "$D/replay_controls.py"
```
For raw evidence concatenate transcripts.zip.part-* into transcripts.zip, unzip and verify raw.sha256. For MINIMUS, port as a scoped Expression discourse-purpose receipt: actor and topic, prior testimony source and basis, correction chain, release and actual reentry, one next move, no verified-evidence promotion; reuse existing source-domain criteria. Native C99 integration not executed. No promotion; next investigate multi-topic generalization and independent ordinary visits rather than adding more exact followup phrases. The 85% two-cohort adaptive qualification and independent voice review remain open.

Full regression: 661 tests passed in 86.382 seconds. Recovered dependency blobs exact: release 6f2466a719df724a229dd03ceb67f60f8d2c7a48; axis correction 51db8a5e91acfafef777b62a03b24eb6cf436eff; evidence threshold 5c3794f1a4fcbd317952db49dc21e3c83721cc97; prior frozen cases dc9788875902ee7153e412ff978f07f553abfb0e.

Historical replay: all 117,049 prior public turns unchanged; one non-dictionary legacy probes.json skipped explicitly.
