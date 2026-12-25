# A question needs to receive its answer
2026-12-25, 02:10 CT wake. Baseline `7557503f668f3d6fd8adeb2343ccf1c7edb52312`, isolated ordinary-dialogue lineage.

## Observation and mechanism
Two response-contingent baseline visitors exposed a recurring defect unrelated to optical trials: the Doctor asks a personal question, then treats the exact answer as an unexplained request for his opinion. Eleanor answered his printing question with hand composition; Nora answered his painting question with garden colour. These were replayed verbatim in the frozen fixture, together with variations, other topics and controls. Fixture SHA256 21228b53062a10ba683d5674cfca6dbac80ccc4995b3eb3a9025d89e684a1aad, frozen before changes. These are authored development cases, not held-out human conversations.

`QuestionReturnVisit(Individual(), visitor).turn(text)` in `pach_question_return.py` consumes one answer to an actually delivered social question. The slot is tied to the visitor, public pair and history length, with a typed origin (printer/typesetter or painter), exact delivered question and bounded answer patterns. It cannot consume an answer on a new topic or after an intervening turn; previous recognized routes win. No fact about the visitor is independently verified, no private knowledge written, no action executed, and no new facts about the Doctor claimed. The response-contingent principle reuses the reviewed topic and responder method in ChatScript `WIKI/PAPERS/Writing-a-Chatbot.md`, pinned `8ff9006b5ddee13a067a39285ba50744f6ba7089`, MIT, reviewed at the preceding wake. Original replies, not imported dialogue.

Period grounding: Thomas MacKellar, *The American Printer*, https://www.gutenberg.org/files/56817/56817-h/56817-h.htm, sections on composing and correcting omitted words (actual hand composition and proof correction); John Ruskin, *Lectures on Art*, 1870 Oxford lectures, https://www.gutenberg.org/cache/epub/19164/pg19164-images.html, §§126 onward and discussion of colours of reflected light, flowers and flowing water pp. 119-124. These sources ground subject matter, not the Doctor's biography. No audiovisual review or film quote.

## Reproduce
```sh
python -m unittest discover -q
python evaluation/pach_visit.py --mode hybrid-integrated-label-evidence-offline --cases evaluation/evidence/2026-12-25-question-return/cases.json --output /tmp/before.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-question-return-offline --cases evaluation/evidence/2026-12-25-question-return/cases.json --output /tmp/after.jsonl
python evaluation/evidence/2026-12-25-question-return/replay_controls.py
python evaluation/evidence/2026-12-25-question-return/adaptive.py
```

## Actual results
- 26 visits, 65 matched CLI turns per arm, 10 generic repairs replaced with specific reactions across two domains; 51 identical replies; four subsequent generic repairs changed wording due to history. All 16 other visits have unchanged reply text and traces apart from timing/mode. Eight participant, history, length and fresh-session mutation checks, plus one wrong delivered question test.
- 1,082 older CLI turns reproduced exactly after removing mode and elapsed_ms. The non-CLI referent-probe fixture is excluded from this replayer. Full unit suite 291 parent to 294 candidate passed.
- Four post-change response-contingent visitors per arm (16 actual turns each), deliberately author-aware. Two target answers were received rather than repaired; two novel inputs (working at press, paint box from aunt) still failed and neither subsequent target continuation was answered. No independent quality verdict, no broad dialogue or final gate. All calls zero. No native MINIMUS integration.

Matched reply: "Reading the proofs." Before: "Which part do you want my opinion on?" After: "A very necessary occupation. The finest sentence in the world is not improved by a missing word." An explicit answer has acquired an appropriate next turn, not merely another topic card.

Raw JSONL shards concatenate in lexicographic order (exact saved SHA256):
- before-*: 4d4ed0aa8a79329893864250dea6dc075627c81c602030fba5a87be3b0156b10
- after-*: 83be14d5ddc71e2672efba582019bdb531e90e042b49bc11850f69f2cfc16815
- adaptive-*: abfbfee70d61f1483d99105a885ae07860e0c40767ed339842d0dc039b0f52aa

## Handoff
MINIMUS Expression may consume the typed question/answer relation rather than interpret an answer as a new unsolicited task. Preserve the exact delivered question, visitor source, and expiry; do not use this Python class as a native C99 claim. Current interface is opt-in `hybrid-integrated-question-return-offline`, all earlier modes unchanged. Next: investigate a visitor explicitly pointing out that they answered the Doctor's question, and whether the Doctor can acknowledge his own missed conversational turn without falsely accepting arbitrary statements. Avoid unbounded semantic guessing. Existing 85% independent adaptive and voice qualification gates remain outstanding.
