# MINIMUS Expression donor: evidence-request uptake

Scheduled Dec 27, 2026, 7:10 PM CT. Parent 0a55224e75fa43926fb71dadca64219ca6cbe010; tree 77e0017c1e72d4fa3cc633303c9255316939b4a4. Reconstructed and verified every selected source blob. Main 853b84dee286e708c7080e04e2ff82b157ed8685, handoff ba1ea86e30b281e0515f6ba74e5541926d07f57c, integration 5a0ada73cb7adb5709e697c33a7f334586f6010c remain unchanged.

## Runtime change

The earlier semantic judgment answered a request for further evidence, but the next ordinary statement (e.g. "I shall look for that information.") triggered a generic question. Pretorius would neither equate a plan with evidence nor compel the visitor to investigate. New opt-in JudgmentUptakeVisit extends SemanticJudgmentVisit. It binds a one-turn witness to the previous actually delivered evidence judgment and visitor, consumes it on any turn, and admits four bounded conversational acts only on a zero-call repair: intention, inability, explicit decline, reported possession. No fact, commitment, corroboration, evidence receipt or assent is inferred. Actual content reports still abstain rather than fabricate a topical inference. This is a small generic intent selector, not a new subject bank. Existing modes unchanged.

TADS [ConvNode](https://www.tads.org/t3doc/doc/libref/object/ConvNode.html) documents actor-bound, immediately preceding context and nonsticky expiry. This informs the witness lifetime; no code copied. [Mill, A System of Logic, vol II, seventh edition 1868](https://www.gutenberg.org/cache/epub/35421/pg35421-images.html), Book III, distinguishes evidence and inference, as reviewed previously; the new lines distinguish a prospective search from evidential content, rather than adding historical claims. No audiovisual review or independent human ratings.

## Results

Frozen original fixture SHA256 5de559a9db4c0625297f423356306f290711152ff6e679064cf75b48e6872930, written before implementation. 78 matched eyewitness visits (714 turns per arm), repair counts 84 to 48, 36 recognized uptake opportunities, 672 exact rows; six repeat fallback lines changed by history but did not reopen the witness. 54 post-implementation document-source transfer visits (486 turns per arm), repairs 54 to 30, 24 recovered across four classes, 462 exact rows. Transfer fixture SHA256 5f4893f49a0d2eb41e111194941fcea6b03c7e0ef3d3cefda4c1cb2c811d1068. None of the quoted, third-person, compound, topic-change, evidence-content, stale or repeated final turns claimed uptake. Six actual response-contingent author-aware visits (60 turns per arm), repairs 12 to 7; five uptake statements acknowledged, one "I have no evidence" still falls through, as does the subsequent closure. No new evidence established. All zero model calls. Not a human/blinded assessment; no proof of broad conversation quality. Repeat response changes are explicitly counted, not hidden as identical.

Example: after the Doctor asks whether two instruments were independently tested, "I cannot obtain that evidence" now receives "A pity. We shall have to leave that question unsettled, then." An actual reported result is intentionally not reclassified into a prospective action. 585 unit tests passed; 12,040 earlier traces exactly unchanged, one incompatible legacy fixture skipped (see regression.json).

## MINIMUS port seam

Port uptake_intent(raw) to a bounded C99 grammar returning intention, unavailable, declined, reported_possession or none. Host keeps actor, exact prior delivered judgment, source/detail provenance, one-use expiry and repair-only precedence. It emits an authored response with the trace flags verified_fact, evidence_received, document_inspected, commitment_created and assent_inferred all false. No world action. Do not add a persistent commitment based solely on a visitor's own plan. Reuse existing authored character materials and original controls. Native MINIMUS integration and human final qualification remain pending.

## Reproduce

```sh
p=evaluation/evidence/2026-12-28-judgment-uptake
for arm in baseline candidate; do
  mode=hybrid-integrated-semantic-judgment-offline
  test "$arm" = candidate && mode=hybrid-integrated-judgment-uptake-offline
  python evaluation/pach_visit.py --mode "$mode" --cases "$p/cases.json" --output "$p/$arm.jsonl"
  python evaluation/pach_visit.py --mode "$mode" --cases "$p/transfer.json" --output "$p/transfer-$arm.jsonl"
  python "$p/adaptive.py" "$arm" > "$p/adaptive-$arm.jsonl"
done
python "$p/compare.py"
python -m unittest discover -q
python "$p/replay_controls.py"
```

Six raw dialogue transcripts in transcripts.zip with hashes in raw.sha256. Next: stop expanding the uptake vocabulary. Test an actual new evidential detail offered after a judgment (report versus source inspection versus an irrelevant detail), and whether the Doctor can respond to it without automatically changing his opinion or creating new world state.
