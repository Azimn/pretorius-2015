# Evidence detail after a request for further proof

2026-12-28 UTC. Parent 1483b81636d6022b3cc5bd548bb5ff3fd2bc7ff9. Experimental offline only. The frozen matched fixture was generated before implementation; SHA-256 in freeze.sha256. Transfer prompts and adaptive visitors were authored afterward and are not independent tests.

The prior runtime asks for missing evidence but repairs actual answers, including a visitor's claimed examination. The new one-turn route consumes only the exact delivered further-evidence judgment for the same visitor and topic. It distinguishes reported results, alleged document contents, inspection without a stated result and ancillary detail. Neither a reported result nor inspection is verified; no world or opinion state changes. No new model calls. Original character lines, not film dialogue.

Example, after the apparatus-capability inquiry: “I examined the apparatus myself.” Rather than a generic request for clarification, the candidate asks whether it could register either result. In the adaptive visitor, the subsequent result still falls back to repair. This is the next concrete gap; do not claim broad transfer or multi-turn evidence handling.

Matched 546 turns/arm: 66 to 36 repairs, 30 scoped responses; 510 exact traces excluding timing and mode. Transfer 270 turns/arm: 30 to 12 repairs, 18 recognized variants; 252 exact. Adaptive 60 turns/arm: 12 to 6 repairs, 6 inspection replies recognized; all 6 subsequent reported findings still missed. 589 unit tests passed. No inference calls.

Source reading: [TADS conversation nodes](https://www.tads.org/t3doc/doc/gsg/convnode.htm) (context-bound dialogue) and [Mill, A System of Logic](https://www.gutenberg.org/ebooks/27942) (distinguishing observation, interpretation and inference). No source prose reproduced. Authored narrow vocabulary, not an independently validated human-quality result; no native C99 or production change. The portable seam is a read-only source-class enum plus actor/turn binding and per-topic missing dimension. Keep any downstream action separately authorized and verified.

Run from repository root:
```
python -m unittest discover -q
python evaluation/pach_visit.py --mode hybrid-integrated-judgment-uptake-offline --cases evaluation/evidence/2026-12-28-evidence-detail/cases.json --output /tmp/baseline.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-evidence-detail-offline --cases evaluation/evidence/2026-12-28-evidence-detail/cases.json --output /tmp/candidate.jsonl
python evaluation/evidence/2026-12-28-evidence-detail/replay_controls.py
```
Raw compressed transcripts are split for transport; concatenate the numbered parts in order and verify raw.sha256. Metrics distinguish matched, transfer, and adaptive outcomes.

Historical replay: 13,535 exact prior traces, zero changes; one non-string fixture skipped (see regression.json).
