# MINIMUS Expression donor: compositional sufficiency and evidence requests

Scheduled Dec 27 2026, 6:10 PM CT. Parent e84168200e972623681de32bb94d562e85340eb1; tree 6ad0ba93bbfdb1e3634c7ead01820329bca57139. 473 relevant blobs reconstructed and hash-verified. Main 853b84dee286e708c7080e04e2ff82b157ed8685; handoff ba1ea86e30b281e0515f6ba74e5541926d07f57c; independent integration 5a0ada73cb7adb5709e697c33a7f334586f6010c. No production/native changes.

## Change

The last stage recovered only exact known question surfaces, including two of six adaptive follow-ups. This stage factors referent, auxiliary, sufficiency, evaluation verb, evidence noun and need into closed lexical slots, matched in six fully anchored grammars. No generic semantic embedding or LLM. Existing exact questions still work. The new opt-in class `SemanticJudgmentVisit` delegates to `semantic_judgment(raw,topic,source,detail)`, which maps a recognized intent to the existing bounded judgment selector. Existing delivered-detail witness, actor ownership, one-use expiry and zero-call repair gate remain in force. The only parent change is a static selector hook. No opinions, facts, evidence grades or actions changed. No new bank of topic-specific replies.

For C99, port `question_intent` as a small token grammar returning insufficient/further_evidence/none; keep the original actor/previous-delivered-response/source/detail witness in the host. Select existing authored judgment by topic and keep the testimony flags false for actual inspection, verified fact and independent corroboration. Do not attach an unrelated external referent or use a global trigger.

Rechecked [TADS ConvNode documentation](https://www.tads.org/t3doc/doc/libref/object/ConvNode.html): its momentary actor-bound topic context, with nonsticky expiry by default, informs the existing one-use gate. [Mill, A System of Logic, 7th edition, vol II (1868)](https://www.gutenberg.org/cache/epub/35421/pg35421-images.html), Book III chapter XXIII, distinguishes independent testimony from secondhand repetition; chapter XXV distinguishes evidence from certainty. The existing lines retain that distinction, no new historic fact or source quotation inserted. Previous report has PARRY, ChatScript and ALICE calibration; no external code or utterances copied. No audiovisual film review or independent human voice assessment.

## Measured result

Frozen fixture SHA256 4be8c1a92ca17191b8ab86fb8a244f0e501ea262445f2872df04f4e021a4aa4f, written before implementation. 196 matched visits, 1,568 turns per arm, repairs 196 to 132; 16/16 development requests and 48/48 topic-separated transfer requests recovered, 132 adverse visits unchanged. 1,504 turns exact ignoring mode/timing. The two development topics and four transfer topics share previously authored upstream prefixes; this is author-aware transfer of question phrasing to existing topics, not a claim of novel domain knowledge or blinded evaluation. Six response-contingent author visits, 60 turns per arm, repairs 18 to 12; all six novel judgment questions answered, no expired follow-up resurrected. The visitor's subsequent intention still receives generic repair; do not count these as successful fully responsive visits. 581 unit tests passed, including an actor-isolation/consumption test and 72 combinatorial intent examples; 10,472/10,472 earlier traces exact, one incompatible legacy fixture listed in regression.json. Zero model calls in both matched arms. No final release gate passed.

For example, following a visitor report of two instruments, "What additional evidence would you want?" now asks whether the instruments were tested separately and the observers reached independent conclusions. The response is a request for evidence, not a claim to have inspected anything. A question about the weather, a quotation, negation, compound demand or another actor remains untouched.

## Reproduce

```sh
p=evaluation/evidence/2026-12-28-semantic-judgment
python evaluation/pach_visit.py --mode hybrid-integrated-detail-judgment-offline --cases "$p/cases.json" --output "$p/baseline.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-semantic-judgment-offline --cases "$p/cases.json" --output "$p/candidate.jsonl"
python "$p/adaptive.py" baseline > "$p/adaptive-baseline.jsonl"
python "$p/adaptive.py" candidate > "$p/adaptive-candidate.jsonl"
python "$p/compare.py"
python -m unittest discover -q
python "$p/replay_controls.py"
```

Raw four transcripts in transcripts.zip, hashes in raw.sha256. Next: stop widening judgment lexicon; test actual visitor uptake of the answer (intention to investigate versus supplied evidence, refusal or topic change). Preserve source custody, no implied commitment or factual verification. Independent human and native MINIMUS gate still pending.
