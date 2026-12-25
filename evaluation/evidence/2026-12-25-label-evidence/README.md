# Label evidence: reconsider a practical recommendation, not an invariant
2026-12-25, 01:10 CT wake. Parent b83b620346e5c1e3e64219e16e2ebc8a0a92f7e6.

Transfer the observation/opinion distinction away from the optical sequence into object identification. Two existing authored opinions (unlabelled jar, spare parts without labels) originally returned generic repairs on reports of found labels and ledger correspondence. Freeze 25 authored development visits before the implementation, including attachment vs loose evidence, mismatch, unrelated subject, question, quoted, hypothetical, hearsay, compound, detour and repeated turn controls.

Period rationale: C. V. Riley, *Directions for Collecting and Preserving Insects*, US National Museum Bulletin 39 Part F (1892), pp.95-97, [Labeling Specimens](https://www.gutenberg.org/cache/epub/39275/pg39275-images.html). A number links a specimen to accompanying records. An unattached label cannot establish that association; a matching number cannot independently verify contents. This is a bounded analogy, not a claim of film dialogue. Behavioral donor: Bruce and Sue Wilcox's 2013 [Writing a Chatbot](https://github.com/ChatScript/ChatScript/blob/8ff9006b5ddee13a067a39285ba50744f6ba7089/WIKI/PAPERS/Writing-a-Chatbot.md), actual text and MIT license inspected; use the rejoinder after the delivered opinion, not a copied line. All new dialogue is original.

Opt-in interface: `pach_label_evidence.LabelEvidenceVisit(Individual(), visitor).turn(text)`; CLI mode `hybrid-integrated-label-evidence-offline`. One adjacent report after the actual bank card, one adjacent register report after the actual label response. Bind both to the exact visitor, history length and last delivered pair. A match on an attached label changes the immediate recommendation from setting aside to examining the linked record; loose evidence or mismatch retains the objection. No object identity, contents, action or observation independently verified; no rewrite of authored convictions. Evidence is visit-local and not durable world memory.

Actual exercise: 79 matched CLI turns in each arm, 22 targeted repairs replaced (including 5 conditional recommendation changes), 50 reply texts unchanged, 7 later generic repair wording changes; no other reply route changes. 1,003 earlier actual CLI turns preserved including optical retrial controls, excluding one non-CLI referent fixture. 291 full unit tests passed (289 at baseline); eight participant/history binding mutations refused; zero model calls. The negative cases are controlled probes, not held-out human validation.

Commands from repository root:
```
python evaluation/pach_visit.py --mode hybrid-integrated-reflection-retrial-result-offline --cases evaluation/evidence/2026-12-25-label-evidence/cases.json --output before.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-label-evidence-offline --cases evaluation/evidence/2026-12-25-label-evidence/cases.json --output after.jsonl
python -m unittest discover -q
python evaluation/evidence/2026-12-25-label-evidence/replay_controls.py
```
Raw transcripts are split in numbered line-complete shards; concatenate in lexical arm order and compare SHA-256 in results.json. Not a MINIMUS native implementation, general natural-language recognizer, independent voice rating or final acceptance. Next: compare response-contingent unfamiliar visitor visits across existing domains, locate failure classes rather than extending the label sequence. Main and all other modes unchanged.
