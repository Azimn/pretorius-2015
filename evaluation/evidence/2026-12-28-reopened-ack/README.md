# Non-assenting acknowledgment during a reopened inquiry
2026-12-28 UTC and Central. Parent 3cfb4265a9fe1242cfe526948e232db34cb2deba. Isolated Python donor.

A visitor saying "I see." after a new report previously received an irrelevant clarification, and the next opinion question lost its referent. An explicit one-turn conversational stay is useful. New opt-in ReopenedAckVisit retains a single actor-local source-bound report receipt across exactly one standalone neutral acknowledgment. It responds to the distinction between a report and observation, or an unresolved question and answer. It then allows the immediately adjacent conditional reassessment; it never labels comprehension as agreement. It checks the exact acknowledgment, report, reopened prompt and source closure. A second acknowledgment, pivot, compound, quote, negation, agreement statement, unbound question or changed actor cannot extend the stay. The original class and default mode remain unchanged.

Frozen matched replay: 3,444 turns per arm; generic repairs 756 to 594, including 108 context-bound acknowledgments, 36 conditional assessments and 18 reserved judgments. 3,210 rows identical; 72 other changes were generic-repair wording only (double acknowledgment, pivot or repetition after the slot is consumed). Those remain weak and no score is claimed for them. Six response-contingent visits, 102 turns each, repairs 18 to 6; the candidate visitors chose an actual opinion question after acknowledgment and a new topic after reassessment. This is not matched adaptive quality scoring. 610 unit tests passed, including actor separation, tampered acknowledgment/report/question/closure and positive/negative controls. CLI replay produced all 3,444 input/reply pairs identically to the direct candidate. Zero model calls. No independent human or film fidelity judgment.

All 20,867 historical turns unchanged, one non-dictionary fixture skipped. Parent source and fixtures matched remote Git blob hashes.

Behavioral donor: TADS 3 conversation nodes, https://www.tads.org/t3doc/doc/libref/object/ConvNode.html and https://www.tads.org/t3doc/doc/techman/t3conv.htm. Non-sticky nodes normally expire unless an output explicitly retains the context. Here, only a bounded acknowledgment retains it; an unrelated topic is free to proceed. Period intellectual reference: Mill, A System of Logic, seventh edition (1868), https://www.gutenberg.org/files/35421/35421-h/35421-h.htm. Provisional reports remain distinct from verification. No borrowed code or dialogue, no claim of audiovisual review.

Reproduce from repository root:
```
python evaluation/evidence/2026-12-28-reopened-ack/replay.py baseline
python evaluation/evidence/2026-12-28-reopened-ack/replay.py candidate
python evaluation/evidence/2026-12-28-reopened-ack/adaptive.py candidate
python -m unittest discover
python evaluation/evidence/2026-12-28-reopened-ack/replay_controls.py
python evaluation/pach_visit.py --mode hybrid-integrated-reopened-ack-offline --cases evaluation/evidence/2026-12-28-reopened-ack/cases.json --output /tmp/reopened-ack.jsonl
```
Raw archive: concatenate the sorted transcripts.zip.part-* files, verify the archive hash in raw.sha256, unzip and verify each transcript hash. Freeze script and hashes included.

MINIMUS Expression: implement one optional stay token referencing exact actor, topic, report receipt and acknowledgment delivery; consume on next input. No belief, consent, action, or commit mutation. Native C99, independent human quality and full ten-organ gates remain unqualified. Next: avoid redundant generic clarification when a visitor rephrases the same question after receiving a provisional assessment, without granting persistent claim authority.
