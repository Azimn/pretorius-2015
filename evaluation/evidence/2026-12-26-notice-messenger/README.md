# Indirect notice and response provenance — 2026-12-26

Parent: f5c3cb44e1270ab89e96ef4640b7497a2fa14a69. Opt-in donor, not native MINIMUS integration. No production change.

## Defect and mechanism

The preceding channel qualifier only recognized direct speech/telephone; it failed even on "face to face" and all subsequent questions about a messenger. Preserve the distinction between what a third party reports, the host's reported response, and delivery of the original letter. A messenger's claim alone does not establish consent. A later explicit report of direct confirmation may update the response, but not receipt; arrival reports can change independently or remain conflicting. Neither channel is independently verified. The frame is immediate-turn and visitor-bound; unrelated, conditional, quoted, cross-person and compound requests do not activate it. No actions, commitments, or external communication are executed.

Source inspiration: Emily Post, *Etiquette* (1922), chapter XI, "The Invitation By Telephone", https://www.gutenberg.org/files/14314/14314-h/14314-h.htm (intermediary may relay an answer; different channels are socially meaningful). TADS 3 technical manual, https://www.tads.org/t3doc/doc/techman/t3conv.htm (conditional topics and exact pattern binding). Original text and mechanism, not imported donor dialogue. No film review this cycle.

## Reproduce

From repository root:
```
sha256sum -c evaluation/evidence/2026-12-26-notice-messenger/freeze.sha256
python evaluation/pach_visit.py --mode hybrid-integrated-notice-channel-offline --cases evaluation/evidence/2026-12-26-notice-messenger/cases.json --output /tmp/prior.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-notice-messenger-offline --cases evaluation/evidence/2026-12-26-notice-messenger/cases.json --output /tmp/candidate.jsonl
python -m unittest discover
python evaluation/evidence/2026-12-26-notice-messenger/replay_controls.py
```
The raw JSONL capture is split at line boundaries. Adaptive script writes fresh logs into an empty output directory.

## Evidence

- Frozen 16 visits, 124 turns. Prior 45 generic repairs, candidate 12; 33 replaced, 91 exact controls including all seven guard/original groups. No model calls and no verified external facts or commitments created.
- Five fresh author-aware adaptive visits, 45 turns per arm: 20 to 4 repairs, with remaining gap "My host sent word through a servant." Different follow-up inputs were selected by replies, so this is not matched quality evidence.
- 438 unittest tests passed. Historical replay 5,127/5,127 identical (one non-CLI-shaped fixture excluded as before). No independent human/film rating; route counts are not fully responsive scores. No claim that 85% release gate or C99 native integration is met.

## Portable seam

`pach_notice_messenger.py`: immutable MessengerEvidence(event, receipt, channel, reported_response, host_response), pure begin/follow functions returning state+stage+line or None. NoticeMessengerVisit integrates only on the immediately pending source question or a matching live frame, zero-call generic repair, unquoted input. A C99 donor can reproduce fields as bounded enums plus event ID and turn-owner token; do not treat visitor testimony as world-state action. Next: qualify attributed servant/third-party transfer without importing messenger assertion as verified authorization.
