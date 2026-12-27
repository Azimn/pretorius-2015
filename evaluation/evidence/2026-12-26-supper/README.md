# Supper discussion donor, 2026-12-26 06:10 Central wake

Parent `bbab0b90539ea4a070a817decc89bb949ac41f7e`. Isolated opt-in mode `hybrid-integrated-supper-offline`. Baseline `hybrid-integrated-concert-offline`. The prior response-conditioned visitor policy exposed a social story that repeatedly received generic repair. The new table-driven edge selector offers a small portable mechanism for ordinary disclosures, detail requests, opinion, disagreement and closure without a model. A unique full utterance match and exact last delivered visitor/turn/reply binding are required; unrelated pivots expire the exchange, quoted/compound statements and ambiguous edges are refused. No witnessed event, fact, or external commitment is inferred. The reply addresses the reported event rather than claiming to have attended it.

Period context: Emily Post, *Etiquette in Society*, 1922, chapter VII Conversation, https://www.gutenberg.org/files/14314/14314-h/14314-h.htm (discussion, humor and changing topics). Her advice about avoiding argumentative fixation is context, not film canon or a requirement that Pretorius be agreeable. Previously reviewed Wilcox topic/responder sequencing and ChatScript rejoinder adjacency informed the table. Original authored replies, no imported dialogue.

## Measured results

- Frozen development cases: 11 visits, 40 actual CLI turns each, repairs 39 to 19, 20 supper routes, one existing preference route unchanged.
- Two reused response-conditioned cohorts (120 turns each): repairs 83 to 75 and 85 to 77, eight additional supper replies each; other route counts unchanged. These are not independent or turn-matched evaluations.
- Three author-aware post-build transfer visits (16 turns): repairs 15 to 3, 12 supper routes, one older preference reply. This checks bounded variation and pivot, not open-ended generalization.
- 373 unit tests passed; 4,495 historical CLI turns identical (one non-CLI referent fixture excluded). All new routes zero inference calls. No human voice score, native MINIMUS integration or broad 85% quality qualification claimed.
- Representative reply: visitor says the hostess deserved a peaceful evening. Pretorius recognizes her prerogative but maintains a dry contrary opinion about the lack of wit. Pudding closes the exchange without a needless question.

## Reproduction

From repository root:
```
python -m unittest discover
python evaluation/pach_visit.py --mode hybrid-integrated-concert-offline --cases evaluation/evidence/2026-12-26-supper/cases.json --output /tmp/supper-before.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-supper-offline --cases evaluation/evidence/2026-12-26-supper/cases.json --output /tmp/supper-after.jsonl
python evaluation/evidence/2026-12-26-supper/adaptive_compare.py /tmp/new-empty-directory
python evaluation/evidence/2026-12-26-supper/replay_controls.py
```
Raw JSONL is split on line boundaries, concatenate each named sequence in lexical order. The reusable interface is `select_edge(rules, previous, utterance)`: rules carry allowed predecessors, next state, compiled fullmatch pattern and original reply. MINIMUS can port bounded matching and unique-edge logic separately from runtime binding; require real delivered-turn identity and avoid treating visitor reports as world facts. Next: reuse the selector for an existing dialogue class or qualifying new social topic without copying another set of state machinery. Main and production unchanged.
