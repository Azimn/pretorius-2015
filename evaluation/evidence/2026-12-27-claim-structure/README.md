# MINIMUS Expression donor: actor, event and complement composition

2026-12-27, 2:10 PM CT wake. Exact baseline 577b39872f4c5549c19fe1ccf26a3c9607d948b7, tree 9ef6d392795e8967e17db89e239443c6d231aafa. Main 853b84dee286e708c7080e04e2ff82b157ed8685, handoff ba1ea86e30b281e0515f6ba74e5541926d07f57c, integration 5a0ada73cb7adb5709e697c33a7f334586f6010c unchanged. Synthetic visitors; no model calls.

The prior counterexample handler had six ordinary phrasing failures. It recognized complete word patterns instead of matching a proposition by its actor, event and complement. The new opt-in hybrid-integrated-claim-structure-offline uses topic-specific composition of bounded role, predicate and complement classes. It retains original exact counterexamples, and requires the same actor/turn/actually delivered evidence reply witness. It does not match mere overlap, speculative reports, negated propositions, quotes, compound pivots or questions. It leaves claims as testimony, not verified events, commitments or assent.

Example after a delivered criterion for corroboration: "An independent witness recorded identical readings." Baseline generic repair, candidate "Independent agreement would be useful. I should like to compare their methods as well as their figures." The new language does not presume that an alleged flaw is a specific crack or that comparison proves independence.

## Executed results

Frozen fixture SHA-256 898d6cc053fb6b138d586b623e6104801d7dbdd83066f5710f7976c7065053ae, frozen before implementation: 96 visits, 480 matched turns per arm. Generic repairs 90 to 78; 12 targeted replacements, 468 turns exact (excluding mode and elapsed time), 84 whole non-new-positive controls preserved, including six prior exact replies. Six earlier failed paraphrases separately replayed, 4 recovered and 2 still generic (compound repeated trial and ambiguous unspecified flaw); these were known before design, not unseen held-out results.

Six fresh response-contingent visits written after implementation: 36 turns each, repairs 12 to 6; 3/6 new claims independently reached the intended response, three still generic. Final visitor turns differ by arm, so do not count six matched improvements. Unrecognized ordinary expressions include "He declined the invitation but stayed in his rooms." No broad semantic generalization, voice rating or independent human qualification claimed. Actual original and candidate transcripts and hashes retained. 563 tests passed.

## Reusable interface and adaptation

pach_claim_structure.structured_claim(raw, topic) returns an original conditional line or None. Share lexical classes locally, not unrestricted synonym replacement. The C99 Expression equivalent can use small token/phrase tables and anchored slot composition while holding a one-turn actor/topic/delivered-reply witness. No neural call, no belief mutation: the knowledge and memory organs own verification. Keep explicit distinction between an allegation and established fact. No MINIMUS integration executed. Adaptation should be driven by fresh visits and actual false negatives rather than a larger phrase bank.

Behavioral donor: [ChatScript basic user manual](https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Basic-User-Manual.md) and [Wilcox pattern-matching paper](https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Paper-Pattern-Matching-for-Natural-Language-Applications.md), retrieved this wake, describe concept taxonomies and pattern-based conditioning. Used the concept of reusable semantic classes, not copied code or dialogue. Historical inspiration: [Mill, System of Logic, Book III](https://www.gutenberg.org/files/27942/27942-h/27942-h.htm), distinguishes truth assessed through evidence from an asserted inference; a report is not itself corroboration. It is a period source, not a canonical biography. No film viewing or independent ratings.

## Reproduce

```
python evaluation/pach_visit.py --mode hybrid-integrated-counterexample-offline --cases evaluation/evidence/2026-12-27-claim-structure/cases.json --output baseline.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-claim-structure-offline --cases evaluation/evidence/2026-12-27-claim-structure/cases.json --output candidate.jsonl
python evaluation/evidence/2026-12-27-claim-structure/adaptive.py baseline
python evaluation/evidence/2026-12-27-claim-structure/adaptive.py candidate
python -m unittest discover -q
python evaluation/evidence/2026-12-27-claim-structure/replay_controls.py
```
Historical replay: 7616/7616 exact; one incompatible legacy referent fixture explicitly listed in regression.json.
