# Movement ellipsis: opt-in MINIMUS Expression donor

Control: e0253a08c0b0dc3de2566c1190901e40949ec4a1. The previously missed “It moved when I did” now follows the existing visitor-reported light and actual change-of-position proposal. The visitor need not repeat the object or the whole action. No global pronoun resolver: one exact next-turn result matcher under the position arm, using the report and proposal already in the visit. Informed by the existing [topic-bounded Wilcox responder method](../../WILCOX_SOURCE_METHOD.md); no new historical fact, model call or borrowed dialogue.

The attached fixed CLI transcripts use new authored variations and negative examples, not independent human evaluation. Two repairs were replaced; one subsequent repair changed its wording only. Quotation, wrong actor/object, question, negation, compound input, intervening turn, absent proposal and original full forms are unaltered. 360 broader controls and 45 recent knock negatives held exactly except timing. “It disappeared beside the door” still receives a repair. No film fidelity or native MINIMUS result claimed.

MINIMUS handoff: pach_movement_ellipsis.MovementEllipsisVisit(Individual(), visitor).turn(text) emits the original input in history and returns (reply, trace). Winner has route=sensory_followthrough, stage=reported_result, experimental_control=position, report.modality=light, report.source=visitor_report, proposed_cause="a reflection", cause_confirmed=false. Bind the pending comparison to the current authenticated participant at the host boundary. Treat the report as evidence, not a fact about the world. Abort on interruption, do not transport a pending reference to a different participant, and compare an otherwise identical visit with the proposal denied or removed.

Reproduce (output files must be new; for exact verification, run the CLI in a scratch checkout and remove the shipped before.jsonl and after.jsonl first):
- sha256sum -c evaluation/evidence/2026-12-16-movement-ellipsis/cases.sha256
- python evaluation/pach_visit.py --mode hybrid-integrated-knock-negative-offline --cases <cases.json> --output <before.jsonl>
- Repeat with --mode hybrid-integrated-movement-ellipsis-offline and <after.jsonl>.
- python evaluation/evidence/2026-12-16-movement-ellipsis/verify.py
- python -m unittest discover -q
