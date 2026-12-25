# Missed-answer correction, December 25, 2026

Parent: 894df314cad9bcddfc682a0364b70f82b13e961b. Isolated offline donor; no default, main, MINIMUS or production change.

Observed in parent adaptive visits: after the Doctor's own question about a visitor's occupation or hobby, an unrecognized answer triggers a generic repair. The visitor's explicit correction then triggers another generic repair. This is a turn-taking failure rather than a missing biographical fact.

Transfer: Josephine Turck Baker, *The Art of Conversation* (1907), rule II, pp. 10–11, https://www.gutenberg.org/files/63995/63995-h/63995-h.htm, directly criticizes asking another question without waiting for the original answer. Wilcox's actual ChatScript responder/rejoinder model, reviewed in the prior label-evidence wake (ChatScript 13.4, 8ff9006b5ddee13a067a39285ba50744f6ba7089, WIKI/PAPERS/Writing-a-Chatbot.md, MIT), motivates adjacency-bound continuation. Here we implement one explicit repair opportunity, not unconditional etiquette or imported dialogue.

## Interface for Expression

Import `pach_missed_answer.MissedAnswerVisit`; instantiate with `Individual(), visitor`; call `turn(text)`. CLI option `hybrid-integrated-missed-answer-offline`. An existing exact question-return slot is consumed normally; only if its adjacent single statement was not understood and the actual delivered reply was a zero-call repair, an explicit next-turn correction can reopen the same question once. The visitor, exact history length and pair are checked twice. No invented understanding, world fact, or persistent memory. `missed_answer_correction` trace records original disclosure, exact question, missed statement and retry limit. Reopened question returns via existing typed answer route; unknown retry never creates a second correction slot. Quoted, compound, hypothetical, negated correction, no context, different question, stale and wrong visitor paths do not trigger.

## Executed evidence

21 author-aware frozen scenarios; 76 matched actual CLI turns per arm. Eight explicit corrections replace generic repair, four subsequent known answers get a relevant reply, 62 reply texts unchanged, two subsequent generic repairs rotate differently. 1,147 prior actual CLI turns identical after removing mode and elapsed time; one non-CLI fixture explicitly excluded. 296 unit tests versus 294 parent, including eight binding mutations. Zero model calls in candidate cases. Raw JSONL shards in order: before-00..03, after-00..03; adaptive-00..01. SHA256 concatenated:
- before d5a5f6011746f83d656abbadd42d18504553983df32e4e69ca2e1ff5a645a968
- after 90b8e47856d9b1ee70585dc60437871312f6510c8cc79a6d71cfcd2df379f98b
- adaptive 6ec72d26e9c875b5590bb4b65ffe22bae0625b31a2c7ec432ece00104d096298

Four additional response-contingent authored visits per arm, 16 real turns per arm: all four explicit corrections handled; three retries answered, one still fails ("Because the evenings are long"). Original unfamiliar answers remain unrecognized; the repair does not falsely declare understanding. Qualify novel motivation answers with broader guarded semantics next; avoid repeated question loops. No independent human or audiovisual fidelity assessment, no promotion claim.

Reproduction: `python -m unittest discover -q`; run `evaluation/pach_visit.py --mode hybrid-integrated-question-return-offline` and candidate mode with `--cases evaluation/evidence/2026-12-25-missed-answer/cases.json --output NEW.jsonl`; run `python evaluation/evidence/2026-12-25-missed-answer/replay_controls.py` and `python evaluation/evidence/2026-12-25-missed-answer/adaptive.py`.
