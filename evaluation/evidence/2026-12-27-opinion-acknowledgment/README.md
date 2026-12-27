# Conversational uptake after authored opinions, 2026-12-27

Base: 7d27a993bd34fee2e61f1a99caf7378bfd99e66e. Opt-in mode:
`hybrid-integrated-opinion-acknowledgment-offline`. No model calls, no
production or native MINIMUS changes.

## Discovery and intervention

A new response-contingent exploration spanning twelve ordinary opinion
topics (instruments, evidence, literature, lighting, patronage, letters,
supper, clocks, teaching, supernatural explanations, annotation and
sampling) exposed the same defect in all twelve: after an opinion was
delivered, an explicit acknowledgment provoked an unrelated generic
question, followed by another repair. See explore.py and raw exploration.

The pure function opinion_acknowledgment(raw) admits three kinds of
explicit single-statement uptake: understanding, recognition of a
distinction, or a new perspective. This does not imply assent, durable
preference, verified fact, or permission. OpinionAcknowledgmentVisit
seals the actual previously delivered single-card exchange to visitor,
turn, input and reply. Only otherwise-unhandled zero-call replies may
change. It conserves the original card and its already-used followup
budget for the next turn; a repeat does not create new entitlement.
Separate visitors, multiple topics, intervening turns, negation, quotes,
questions, mixed requests and stronger authored responses are controls.

## Executed evidence

The 24 frozen visits contain 64 turns per arm. Generic repairs 26 to 11;
14 explicit acknowledgments now receive original short rejoinders, and
one later reason is recovered from the existing opinion bank. Two
remaining generic repairs rotate because the earlier repair count
changed. 47 complete turn/trace records unchanged, disregarding mode and
elapsed time. Ten entire visits (adverse/direct controls) unchanged.
The six response-contingent fresh visitor paths (24 turns/arm) yielded
12 generic repairs at baseline, zero in the candidate; six acknowledgments,
six followup opinions/reasons (including a challenge and a new topic).
These are authored diagnostic visitors, not representative human samples
or independent character ratings.

The ChatScript Tutorial, Explicit Confirmation section, explains
rejoinders in relation to the immediately preceding utterance
(https://chatscript.sourceforge.net/Documentation/ChatScript_Tutorial.pdf#page=17).
We adapt the custody mechanism, not its travel dialogue or code. Baker,
The Art of Conversation (1906), Golden Rules II and V, recommends waiting
for answers and giving the listener a turn
(https://www.gutenberg.org/cache/epub/63995/pg63995-images.html).
The adaptation avoids treating an acknowledgment as a request for another
interrogation, without denying the visitor a subsequent question.
No donor lines imported. The three new replies are authored, not film
quotations or verified film fidelity.

## Transfer to MINIMUS

Use the explicit act classifier plus one delivered-opinion reference and
existing used-followup mask in the native conversation controller. Preserve
visitor/turn ownership and expire on unrelated input. Do not convert uptake
into learned preference or consent; do not invoke the renderer for an
already-supported exact rejoinder unless a separately qualified voice
layer is used. Python reference: pach_opinion_acknowledgment.py;
test_pach_opinion_acknowledgment.py; CLI evaluation/pach_visit.py.
Native C99 translation, independent human voice assessment, and two fresh
120-turn adaptive acceptance trials remain unqualified.

Inputs and adaptive policy were hashed before candidate implementation.
Raw transcripts split on line boundaries, concatenate lexicographically
within prefix and verify raw.sha256. Rerun from root:
```
python evaluation/pach_visit.py --mode hybrid-integrated-motive-undecided-offline --cases evaluation/evidence/2026-12-27-opinion-acknowledgment/cases.json --output baseline.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-opinion-acknowledgment-offline --cases evaluation/evidence/2026-12-27-opinion-acknowledgment/cases.json --output candidate.jsonl
python evaluation/evidence/2026-12-27-opinion-acknowledgment/adaptive.py baseline
python evaluation/evidence/2026-12-27-opinion-acknowledgment/adaptive.py candidate
python -m unittest discover -q
python evaluation/evidence/2026-12-27-opinion-acknowledgment/replay_controls.py
```

Regression result: 534 tests passed; 6,193 of 6,193 historical
turn/trace records identical (one pre-existing nonconforming fixture
excluded, identified in historical.json). All 431 selected base blobs
reconstructed from the published tree and verified before changes.
