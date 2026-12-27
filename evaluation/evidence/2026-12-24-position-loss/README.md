# Position-dependent loss: opt-in Expression donor

Baseline: 06b2f191c52eb422c7301e528a996ca6bab9dbe1, verified live research/dot-pach-ordinary-dialogue-01 on December 24, 2026. No change to main or MINIMUS. The earlier position comparison accepted movement and stillness but not a reported disappearance while the visitor changed position. Targeted development fixture frozen before implementation.

In 74 actual CLI turns per arm, five generic repairs were replaced by a source-grounded scientist reply (four distinct phrasings and the first of two repeated reports). The repeated report after expiry still receives a repair; its repair wording changes because the preceding response changed. All other 68 turns retained the same reply and non-timing trace. 484 additional matched control turns were unchanged; 281 full unit tests passed (279 baseline). Separate-visit, wrong actor/object/action, quote, question, negation, compound, uncertainty, missing proposal, unrelated detour, echo-context and repeat-expiry controls exercised. No model calls. Author-aware development only, not independent human evaluation or proof of MINIMUS natural dialogue.

Example:
- Visitor: It vanished when I stepped sideways.
- Before: Which part do you want my opinion on?
- After: Gone when you changed your position. Interesting. A reflection would account for that, but so would an obstruction. We have not discovered the source of the light.

The existing Wilcox source-method notes (evaluation/WILCOX_SOURCE_METHOD.md) support topic-bound next-turn responders rather than global pronoun guessing. No new borrowed speech or historical facts; geometric interpretation remains a hypothesis. The first test draft asked another experiment without supporting its answer; final wording avoids that unsupported rejoinder.

## MINIMUS handoff

Use pach_position_loss.PositionLossVisit(Individual(), visitor).turn(text), or port the single bounded pattern under the existing position comparison. Required state is the actual adjacent comparison, same participant, source=visitor_report, report.modality=light, proposed_cause=a reflection, cause_confirmed=false. The result route is sensory_followthrough, stage=reported_result, experimental_control=position. The pending comparison is consumed on any intervening turn, including an unrelated query. Do not place the possible explanation in world facts. New mode hybrid-integrated-position-loss-offline only; leave donor baseline unchanged. Native Expression must prove the actual prior public comparison and speaker/receipt custody before accepting the analogous result; no motor-policy forcing. Next test is a separately licensed return-to-original-angle observation if naturally asked.

## Reproduce
From repository root:
- sha256sum -c evaluation/evidence/2026-12-24-position-loss/cases.sha256
- python evaluation/pach_visit.py --mode hybrid-integrated-movement-ellipsis-offline --cases evaluation/evidence/2026-12-24-position-loss/cases.json --output /tmp/position-before.jsonl
- Repeat with --mode hybrid-integrated-position-loss-offline and /tmp/position-after.jsonl.
- python evaluation/evidence/2026-12-24-position-loss/verify.py (compares the retained actual CLI records and reexecutes prior controls)
- python -m unittest discover -q
