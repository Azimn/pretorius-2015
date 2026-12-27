# MINIMUS Expression donor: respond to the detail actually requested

2026-12-27, 4:10 PM CT scheduled wake. Exact baseline 0dde8a0654dac39fc501fa503f7872a3124d23fc, tree 57f7d5c374351f60d8a7d84c67af43c026d5581f. Verified 468 relevant source and fixture blobs from that tree before implementation. Main 853b84dee286e708c7080e04e2ff82b157ed8685, handoff ba1ea86e30b281e0515f6ba74e5541926d07f57c and integration 5a0ada73cb7adb5709e697c33a7f334586f6010c observed unchanged at start. Synthetic visitors, authored lines, zero model calls.

## Defect and smallest transfer

The claim-source route asks a concrete question after reported eyewitness or documentary evidence, but its successor can fail to respond when that question is answered. For example, the Doctor asks what the sponsor observed; "He saw the needle move." yielded a generic clarification. Now the response distinguishes the needle observation and attribution; the original source remains unverified. Another example: a reported common temperature is not proof of identical trial conditions.

`pach_claim_detail.claim_detail(raw, topic, source)` returns (reported detail class, authored conditional reply) or None. Six topical detail families, each with a reported eyewitness or document source. Opt-in `hybrid-integrated-claim-detail-offline` inherits ClaimSourceVisit. The one-turn offer opens only after the exact public claim-source question actually appears in the same actor's history. Intervening turn, foreign actor, altered history, unrelated topic, hearsay, unknown source, quote, negation, condition, compound text, or a different successful route cannot activate the seam. One-time zero-call repair only. No fact established, document inspected, source independence verified, assent inferred, preferences changed or commitment made; source statement and proposition retained as visitor testimony.

The [TADS 3 ConvNode mechanism](https://www.tads.org/t3doc/doc/libref/object/ConvNode.html) makes momentary contextual responses accessible; [official conversation guide](https://www.tads.org/howto/t3conv.htm) covers questions and their context-specific entries. Retrieved primary documentation this wake. [Mill, System of Logic](https://www.gutenberg.org/cache/epub/35421/pg35421-images.html) discusses testimony and inference from particulars; conditional language here preserves the distinction rather than converting reports to verified observations. Original implementation and dialogue, not copied text. C99 donor: a bounded source enum + details selector, actor and turn binding with delivered-question witness, source/proposition references. Never replay actions or turn dialogue evidence into native world observations. No native MINIMUS wiring.

## Actual evidence

Fixture SHA-256 8b740d4316f6581709f89d0ea2953fc7bb6bfeeb914947c2acb982410f22a07d, frozen before implementation. 96 matched visits, 672 turns per arm, generic repairs 96 to 72, 24 substantive response replacements and 648 exact turns (excluding mode/timing). All 72 adverse visits unchanged. Six fresh response-contingent visits authored after implementation, 48 turns per arm; repairs 12 to 8. Four of six new detail phrasings worked, but "He was still living there after a fortnight" and "They drew it up on ropes" remained generic. Closing prompts differ between arms; no matched adaptive improvement or human voice qualification claimed. Authored response should be assessed for naturalness as well as relevance. Next investigate dialogue after one detail is accepted, or the effect of contrasting evidence, rather than expanding the exact two missed phrases mechanically.

## Reproduce

```
python evaluation/pach_visit.py --mode hybrid-integrated-claim-source-offline --cases evaluation/evidence/2026-12-27-claim-detail/cases.json --output baseline.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-claim-detail-offline --cases evaluation/evidence/2026-12-27-claim-detail/cases.json --output candidate.jsonl
python evaluation/evidence/2026-12-27-claim-detail/adaptive.py baseline
python evaluation/evidence/2026-12-27-claim-detail/adaptive.py candidate
python -m unittest discover -q
python evaluation/evidence/2026-12-27-claim-detail/replay_controls.py
```

Raw log zip and individual SHA256 hashes accompany source/fixture/rating results. No broad conversational acceptance, independent human/film evaluation, native integration or release gate claimed.

Full regression: 572 tests passed; 8,744/8,744 previous historical traces unchanged. One incompatible legacy referent fixture reported in regression.json.
