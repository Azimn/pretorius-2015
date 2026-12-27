# MINIMUS Expression donor: source attribution after a reported counterclaim

2026-12-27, 3:10 PM CT wake. Exact baseline bbac66af5c17a8d53ad42f25e8cef3cabdf1b37c (tree bc1583123743dfe8c66c10584f9f9c348b83c0d5). Main 853b84dee286e708c7080e04e2ff82b157ed8685, handoff ba1ea86e30b281e0515f6ba74e5541926d07f57c and integration 5a0ada73cb7adb5709e697c33a7f334586f6010c observed unchanged at start. Synthetic visitors, original dialogue, zero model calls.

## What broke and why
After a delivered conditional response to a visitor's counterclaim, the Doctor repeatedly asked which part the visitor wanted his opinion on when the visitor explained how they knew. This lost the distinction between firsthand testimony, a document, hearsay and an unknown source. The existing documentary path is for a different typed observation; a conditional counterclaim should not synthesize such an observation merely to enter that path.

The new opt-in hybrid-integrated-claim-source-offline binds the exact delivered response and original claim to the immediate next turn. Recognizes a bounded source class and emits an original source-sensitive rejoinder. The original statement remains visitor testimony. No source inspected, independence verified, event established, preference changed, assent inferred or commitment created. Any intervening turn consumes the offer; earlier successful routes win. A quoted, speculative, negated, compound or unrelated statement cannot qualify.

Example: after disputing sponsor credit, "I saw it myself." previously yielded a generic repair; now "Ah, your own account, then. What did the sponsor actually observe?" A report is a basis for further inquiry, not confirmation.

## Executed results
Fixture SHA-256 eca0714b011cf1a05cb9e6870cb25e6c7f77ec0bc88f4b2e69a52560bdad3903, frozen before implementation. 108 visits, 648 matched turns each; repairs 108 to 84; 24 substantive source replies and 624 exact turns (mode and measured elapsed time excluded). All 84 adverse whole visits unchanged. Four source classes across six topical openings. Six response-contingent visits written after implementation: repairs 12 to 8 across 42 turns each. Four of six new source phrasings reached the intended response; "I heard it from the housekeeper" and "I was there when they brought it in" still fail. Final prompts differ between arms; this is not a matched 4-turn improvement or independent quality assessment. 567 tests passed. No voice/human qualification.

## Transfer
pach_claim_source.claim_source(raw, topic) returns (reported source class, original line) or None. A C99 donor can use small phrase tables, one actual delivered response witness, actor/turn association, source enum and exact proposition reference. Keep the witness visit-local. Source classifications are reported, not independently validated. Unlike a database insertion, this expression boundary doesn't assert a world fact. Neither live MINIMUS integration nor reliable subsequent answers to the new question have been demonstrated.

Behavior donor: [ChatScript Advanced User Manual](https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Advanced-User-Manual.md) and [ChatScript Tutorial](https://github.com/ChatScript/ChatScript/blob/master/WIKI/OVERVIEWS-AND-TUTORIALS/ChatScript-Tutorial.md), retrieved this wake; actual preceding output defines access to a local responder. [Mill, System of Logic](https://www.gutenberg.org/files/27942/27942-h/27942-h.htm) distinguishes observation from inference and warns against conflating what was observed with what was imagined. Transfer is provenance-sensitive dialogue, not imported text or canonical biography.

## Reproduce
```
python evaluation/pach_visit.py --mode hybrid-integrated-claim-structure-offline --cases evaluation/evidence/2026-12-27-claim-source/cases.json --output baseline.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-claim-source-offline --cases evaluation/evidence/2026-12-27-claim-source/cases.json --output candidate.jsonl
python evaluation/evidence/2026-12-27-claim-source/adaptive.py baseline
python evaluation/evidence/2026-12-27-claim-source/adaptive.py candidate
python -m unittest discover -q
python evaluation/evidence/2026-12-27-claim-source/replay_controls.py
```

Historical replay: 8096/8096 exact; one incompatible legacy referent fixture is listed in regression.json.
