# Conditional reassessment after reopening a question
2026-12-28 UTC / December 28 Central. Parent 3a202ef512e5bf44d9266378e489f99a7d189f66. Isolated Python donor; no production change.

After an explicit unresolved closure, subsequent reopening, and an actual new report, the previous implementation still responded to "Does that alter your opinion?" with a generic clarification. A new opt-in ReopenedReassessmentVisit preserves the existing one-use continuation mechanism and binds one further reassessment to the exact delivered reopened question, report reply, topic, finding kind, original closure and actor. A new topic, changed actor, tampered source, quoted/compound prompt or unrelated next turn cannot reuse it. It only replaces zero-call repairs. It reuses the existing authored conditional judgment, not new facts or opinions. A report of continued uncertainty reserves judgment; a positive or contrary report can qualify the Doctor's view provisionally. No verified evidence, assent, commitments or world state are inferred.
 
Example: when the apparatus could register only one result, the Doctor says it would strengthen his objection and that he reserves final judgment until the report is substantiated. When the visitor still cannot determine the result, he refuses to draw a conclusion. This is modest epistemic continuity, not proof of long-term memory.

Matched frozen baseline before code: 2,514 turns per arm, generic repair 450 to 390 (54 conditional assessments, 6 reserved judgments), 2,436 exact rows, 18 additional changed generic-repair wordings on repeated requests after consuming the one-use slot; those remain weak. Wrong topic, quote, compound, expired, gap, bare report, no closure, deliberate close and intervening independent topic controls remain unchanged. Six response-contingent visits per arm, 96 turns each, 18 to 6 repairs; visitor chooses new topic only after actual reassessment, otherwise tries clarification. Not a matched adaptive quality score. 606 unit tests passed. 18,353 historical turns unchanged, one non-dictionary fixture skipped. Actual opt-in CLI all 2,514 input/reply pairs equal to direct candidate. Zero model calls. Exact parent source/fixtures verified by Git blob hashes. No independent human or audiovisual rating.

Reproduce from repo root:
```
python evaluation/evidence/2026-12-28-reopened-reassessment/replay.py baseline
python evaluation/evidence/2026-12-28-reopened-reassessment/replay.py candidate
python evaluation/evidence/2026-12-28-reopened-reassessment/adaptive.py candidate
python -m unittest discover
python evaluation/evidence/2026-12-28-reopened-reassessment/replay_controls.py
python evaluation/pach_visit.py --mode hybrid-integrated-reopened-reassessment-offline --cases evaluation/evidence/2026-12-28-reopened-reassessment/cases.json --output /tmp/reopened.jsonl
```
Raw archive: concatenate lexically sorted parts to transcripts.zip, verify raw.sha256, unzip and verify individual hashes. The freeze script defines cases before candidate implementation. Repeated/close/pivot gaps remain intentionally limited.

Source checked: ChatScript Basic User Manual cs12.31 (2022), https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Basic-User-Manual.md (output-conditioned rejoinders and one-use conversational state); Mill, A System of Logic, seventh edition (1868), Book III ch XIV, https://www.gutenberg.org/files/35421/35421-h/35421-h.htm (provisional hypotheses versus verified inference). Functional donor and original authored dialogue only; no copied code or claims of film viewing.

MINIMUS Expression handoff: retain actor, topic, closure receipt ID, reopened question ID, delivered report ID, report category and one-use eligibility; reassess only adjacent bounded request and actual delivered report. Transfer as a lightweight receipt check, not a new knowledge engine. Native C99 integration, independent human judgments and final quality gates remain unqualified. Next improve intervening simple acknowledgment without extending an actor's claim ownership or treating it as assent.
