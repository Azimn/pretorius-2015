# Recognition-only direct-address trial, December 16, 2026

Baseline: `8a48245dbd348b3dda8b3330193880354437eaff`. The candidate adds only an opt-in mode, `hybrid-integrated-vocative-recognition-offline`. It removes a single terminal comma-address (“Doctor”) in the recognition view for bounded evidence, sensory and baking responders; it does not remove it from visitor input, committed history, input to ancestor fallbacks, or the exact raw report fields retained by the baking responder. No new dialogue or historical knowledge. The existing modes keep the identity recognition view. No model calls, human ratings, new film review, or promotion.

The prior development diagnostic used full-input rewriting. This run reproduced its 10 repair-to-substantive changes on 27 matched turns without rewriting the history. It deliberately did not transfer the extra acknowledgment of a generic topic closure: ordinary closure routing is out of scope. The instrument “The same result” and “Does that settle it?” still missed. Quote, third-person, denial and compound guard cases in that diagnostic did not change. Across 360 matched longstanding controls, both replies and traces other than timing were unchanged.

Fresh fixtures were frozen before editing; they used new visitor wording within two already-developed domains, not held-out domains. A deterministic visitor chooses its next utterance based on the previous actual reply; the four additional negative-control turns are fixed. Overall repairs 11/14 → 8/14. In the optical visit, non-repair replies increased from 1/5 to 4/5. The first three new replies took up the light, distinguished hypothesis from observation, and suggested changing angle. Pretorius still failed to recognize the visitor's result “It moved when I did, Doctor.” The cellar visit never bound “a faint knock from the passage”; all four missed turns remained missed, and the chair request still worked. The two arms used different fourth window prompts under the preregistered visitor policy, so aggregated repair count is descriptive, not a matched item score. These are author-aware short visits, not a believability pass.

The donor principle is the topic-bound responder/rejoinder in [the Wilcox source notes](../../WILCOX_SOURCE_METHOD.md) and [Suzette](https://github.com/ChatScript/ChatScript/blob/9f5eec4736ba22bd992a6498c1e0052e2a795125/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md). Existing baking evidence remains grounded in [Beeton (1861), §§1702–1703](https://www.gutenberg.org/cache/epub/10136/pg10136.html); no donor text was imported. The next independent trial should target response interpretation, not expand the address regex: test movement ellipsis against matched negative, wrong-actor and retraction examples, while independently testing “knock” as a reported sound.

Run from repository root:
```sh
D=evaluation/evidence/2026-12-16-vocative-recognition
sha256sum -c "$D/fresh.sha256"
python "$D/run.py" "$(mktemp -d)"
python -m unittest discover -q
python evaluation/pach_visit.py --mode hybrid-integrated-vocative-recognition-offline --cases evaluation/evidence/2026-12-15-vocative-transfer/cases.json --output /tmp/vocative-cli-new.jsonl
```
