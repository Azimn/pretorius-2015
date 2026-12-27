# MINIMUS Expression donor: answer the objection, not the word "but"

2026-12-27 10:10 America/Chicago wake. Baseline 0e45f07390d96e894d4ac44514fb40b36d4c94a6. Source tree c8b578f85d3ee8ebe28dac23f4cc2729e1fd7f0d. All inputs synthetic.

## Demonstrated gap and change

The Doctor could deliver a reason, but when opposed on that precise premise he returned a generic request for clarification. Frozen matched cases before editing: 24 visits, 71 turns per arm. Six specific objections now receive six distinct authored rejoinders, with no model calls. Generic repair 30 to 24, 59 rows exactly identical (excluding mode/timing), six substantive replacements, six shifted generic fallback wordings on immediate repetition. All 18 adverse/control visits unchanged. A separate six-visitor response-contingent exercise (24 turns each, six alternate phrasings also covered by unit tests, not genuinely held-out human dialogue) reduced repairs 12 to 6. The remaining six replies to acknowledgment are still generic. These are targeted engineering diagnostics, not voice or general conversation qualification.

The opt-in `hybrid-integrated-opinion-challenge-offline` mode adds `pach_opinion_challenge.py` atop OpinionReasonVisit. The reusable pure selector `opinion_challenge(raw, topic)` accepts a single unquoted declarative statement matching an explicit, topic-specific premise. The visit adapter opens a one-turn slot only after actual delivery of an authored reason and binds it to visitor, turn count, exact last exchange and topic. It consumes the slot on the next turn; only a zero-call generic repair may be replaced. A new subject, absent reason, quotation, compound request, negation, wrong topic, or repeated objection does not earn a response. The spoken reply is updated in actual history. No verified fact, belief update, permission, commitment, or inference of assent is created. The response addresses the visitor's hypothetical/claimed premise, not an assertion about a real sponsor or apprentice.

## Sources and transfer

* TADS 3 author documentation, [Programming Conversations with NPCs in TADS 3](https://www.tads.org/howto/t3conv.htm), ConvNode objects, entering and leaving nodes, and topic entries. Read the example of a context-dependent response plus automatic exit after an unrelated reply. Adapt the transient position and intentional exit only, not code, prose or exclusive default routing; unrelated questions still use the ordinary parent.
* Edith B. Ordway, [The Etiquette of To-day](https://www.gutenberg.org/cache/epub/22417/pg22417-images.html), copyright 1918, revised edition 1920, Chapter IV. Read the treatment of pertinent debate, weighing specific arguments courteously, and avoiding a compulsive last word. We deliberately preserve Pretorius's dry disagreement rather than adopting the etiquette rule as a personality override. All six lines are newly authored inferred character material, not film quotations or period evidence about his biography.
* McClelland cue sheet and previously checked donor atlas remain seek/reference leads. No audiovisual review or independent human fidelity rating performed in this run.

For a C99 Expression adapter, preserve one transient delivered-reason key plus visitor/turn/output witness; match an explicit bounded premise family, select the authored reason-specific response, consume the slot and return ordinary routing otherwise. Do not translate the visit-local challenge into a durable mental state or grant mutation authority. Existing bank and offline modes unchanged. No native integration, main merge, human qualification, or production change. Next: ordinary acknowledgment/dissent directed at the delivered objection response, after verifying actual failure, without equating uptake with agreement.

## Reproduce
```
python evaluation/pach_visit.py --mode hybrid-integrated-opinion-reason-offline --cases evaluation/evidence/2026-12-27-opinion-challenge/cases.json --output baseline.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-opinion-challenge-offline --cases evaluation/evidence/2026-12-27-opinion-challenge/cases.json --output candidate.jsonl
python evaluation/evidence/2026-12-27-opinion-challenge/adaptive.py baseline
python evaluation/evidence/2026-12-27-opinion-challenge/adaptive.py candidate
python -m unittest discover -q
python evaluation/evidence/2026-12-27-opinion-challenge/replay_controls.py
```
Raw transcripts and individual SHA-256 receipts in this directory. 551 complete unit tests passed. Historical replay counts separately in regression.json.
Historical replay: 6,627/6,627 exact, including the eight intentional repairs from the preceding wake. One legacy incompatible referent fixture excluded (listed in regression.json).
