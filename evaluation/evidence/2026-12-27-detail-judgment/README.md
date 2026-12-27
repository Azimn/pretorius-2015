# MINIMUS Expression donor: distinguish evidence from a settled judgment
Dec 27 2026, 5:10 PM CT scheduled wake (started early at 5:06 PM CT). Parent 458fbe595551f7a1cb942cb3e8328a0e718f1ccb, tree e53fd1bed76634dffe8bb6d75241fdd8d341c103, 470 relevant source/fixture blobs verified before change. Main 853b84dee286e708c7080e04e2ff82b157ed8685, handoff ba1ea86e30b281e0515f6ba74e5541926d07f57c and integration 5a0ada73cb7adb5709e697c33a7f334586f6010c unchanged at start. No native MINIMUS change; opt-in Python donor only.

The previous seam accepts a reported detail, but when a visitor asks whether that settles the issue, the Doctor forgets what was just discussed. In the baseline, all 48 qualified requests for sufficiency or further evidence end in generic clarification. For example, after a report of a second instrument: "Does that settle the matter?" becomes a relevant distinction between a separate instrument and independent observations. The original opinion remains revisable; a report does not certify a fact.

`pach_detail_judgment.detail_judgment(raw,topic,source,detail)` returns a bounded judgment class and an original spoken line, or None. Two moves, six topical evidence requirements. The opt-in `hybrid-integrated-detail-judgment-offline` inherits ClaimDetailVisit. Same actor, exact delivered response, exact immediately preceding recognized source/detail, single question, one-use; only replaces a zero-call generic repair. No durable belief, disposition toward another person, actual inspection, fact, consent or action inferred. The dialogue preserves source, proposition, report detail and delivered response in its trace.

C99 handoff: reuse existing source/detail enum and actor/turn/public-delivery witness, two question intents and a small table of topical criteria. Allocate only one optional ephemeral context. Preserve source and detail as testimony, not sensory fact. Do not open an affordance just because a report exists in memory; require the delivered response. No native runtime or memory mutation.

## Donor calibration
- [TADS ConvNode](https://www.tads.org/t3doc/doc/libref/object/ConvNode.html) describes temporary actor-associated context; preserve the immediate context boundary rather than permanent keyword matching.
- [ChatScript Harry control script](https://raw.githubusercontent.com/ChatScript/ChatScript/master/RAWDATA/HARRY/simplecontrol.top) tries a rejoinder first in per-sentence processing; we use a more restrictive opt-in only-after-repair path to preserve existing priorities. Checked actual example, did not import code or dialogue. License link retrieval failed; no reuse requiring license.
- [PARRY/DOCTOR actual 1972 session, RFC439](https://www.rfc-editor.org/rfc/rfc439) repeatedly shows generic requests for explanation failing at specific topic continuity; do not reproduce its pathology or copy text.
- [ALICE2 bot profile AIML](https://github.com/blobcity/chatbot/blob/master/bots/alice2/aiml/bot_profile.aiml) source header identifies ALICE AI Foundation and GNU GPL; the source illustrates authored response categories. No text or source copied.
- [Mill, System of Logic, volume II](https://www.gutenberg.org/cache/epub/35421/pg35421-images.html), testimony and independent witnesses: secondhand corroboration and independent corroboration are different. This motivates the conditional separation of independent instruments from independent observations, rather than importing textual examples.

1935 released film remains sole canon. Current original lines are period-inspired adult fictional dialogue, not film quotes. The McClelland cue sheet and authorized TCM title are seek leads, not audiovisual review. No independent human voice validation.

## Results
Frozen fixture SHA256 243942d28e1ba036aa5d6d1b649d54bbd133a75a165441d0cdc8df4090abe63d. 132 matched visits, 1,056 turns per arm. Generic repairs 120 to 72; 48 substantive replacements, 1,008 exact turns after removing mode/timing, all 84 adverse visits unchanged. Zero model calls. Six fresh response-contingent nine-turn author visits, 54 turns per arm, generic repairs 12 to 10: only two of six follow-ups worked, and both were already supported phrasing families. No genuinely novel paraphrase recovered. Missing question mark, "Are you satisfied with that?", "Would you call that conclusive?", and "What else must I establish?" all still generic. No claim of broad generalization. No independent adaptive quality or film gate passed.

Next: qualify a broader but semantically controlled question-intent recognizer on distinct held-out topics and user phrasing, or evaluate an existing bounded parser rather than adding individual exact strings indefinitely. Preserve negation, quoted language, compound requests, foreign topics, actor and expiry controls.

## Reproduce
```
python evaluation/pach_visit.py --mode hybrid-integrated-claim-detail-offline --cases evaluation/evidence/2026-12-27-detail-judgment/cases.json --output baseline.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-detail-judgment-offline --cases evaluation/evidence/2026-12-27-detail-judgment/cases.json --output candidate.jsonl
python evaluation/evidence/2026-12-27-detail-judgment/adaptive.py baseline
python evaluation/evidence/2026-12-27-detail-judgment/adaptive.py candidate
python -m unittest discover -q
python evaluation/evidence/2026-12-27-detail-judgment/replay_controls.py
```
Full regression: 577 tests passed; 9,416/9,416 previous historical traces unchanged. One incompatible legacy referent fixture reported in regression.json.
