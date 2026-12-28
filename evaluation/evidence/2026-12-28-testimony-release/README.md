# Releasing an unresolved testimony topic, 2026-12-28
Baseline 7b46b517b5620346c4feb76abdc5cb0164fa00b6, tree 1bd790c31baccd462b2b190f2fe100638d24fa9e; 718 exact selected files verified. Isolated research branch only.
## Donor calibration (fourth cycle)
- [Actual 1972 PARRY/DOCTOR transcript, RFC439](https://www.rfc-editor.org/rfc/rfc439.html) shows repeated topic requests failing to interrupt the dialogue and explicit frustration with repetitious questions. Borrow sustained individual motives, not pathology or inflexible repetition. Transcript evidence only, no PARRY source reuse.
- [Wilcox and Wilcox, 2011](https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md), gambits section, distinguishes conversational control from direct response and immediate rejoinders. Do not initiate a gambit over explicit visitor release. [ChatScript source repository](https://github.com/ChatScript/ChatScript) displays MIT license; sample source distinguishes responder and nested immediate continuations. No imported code.
- [AIML libraries examples](https://pandorabots-admin.github.io/docs/aiml-libraries/) use prior-output-bound categories. [AIML basics](https://pandorabots-admin.github.io/docs/aiml-basics/) describes original ALICE set as GPL. The new source uses original grammar and no donor scripts.
- [J. S. Mill, System of Logic, 7th ed., vol II, 1868](https://www.gutenberg.org/files/35421/35421-h/35421-h.htm), chapter on evidence for disbelief distinguishes suspended judgment and disbelief. Topic closure and evidential judgment are separate. Original character writing, no film playback or independent character rating.
## Implementation
The visitor can stop a discussion even when Pretorius has not decided which testimony is correct. `pach_testimony_release.TestimonyReleaseVisit(Individual(),visitor).turn(text)` offers one bounded rejoinder based on an exact delivered two-axis testimony, correction, or verification reply. It checks the actor, exact history, and underlying source pair. A full-sentence compositional release grammar admits direct requests and temporary suspension, not conditional, quoted, negated, compound or unrelated inputs. Only replaces repair routes. It distinguishes leaving the topic from resolving the question; no world, belief or commitment mutation and no assumed assent. Subsequent unrelated conversation remains normal.
## Matched execution
216 frozen visits, 4,068 turns per arm, 30 explicit-release repairs replaced, 4,038 exact rows maintained. Six positive release prompts were already supported by the baseline habit route and remain untouched. All 180 negative visits unchanged. CLI actual 4,068 replies match API. Zero model calls. 
Visitor: "Let us leave the question for now."
Baseline: "Which part do you want my opinion on?"
Candidate: "Very well. We need not settle it today. A question can remain open without occupying the entire evening."
Fresh response-contingent development visits tested six alternate release expressions; candidate 3/6, baseline 0/6. Subsequent gin question reaches existing opinion; subsequent generous-patron question still gets generic repair in these adaptive contexts, so topic release does not establish broad conversation quality. Three unfamiliar expressions failed both; no independent human assessment.
## Reproduction
```sh
D=evaluation/evidence/2026-12-28-testimony-release
python "$D/freeze.py"
(cd "$D" && sha256sum -c freeze.sha256)
python "$D/replay.py" baseline >"$D/before.jsonl"
python "$D/replay.py" candidate >"$D/after.jsonl"
python -m evaluation.pach_visit --mode hybrid-integrated-testimony-release-offline --cases "$D/cases.json" --output "$D/cli.jsonl"
python "$D/compare.py"
python "$D/adaptive.py"
python -m unittest discover
python "$D/replay_controls.py"
```
Raw transcripts: cat transcripts.zip.part-* > transcripts.zip; unzip; check raw.sha256. For MINIMUS Expression port, distinguish topic-release from epistemic resolution. Use actor-local delivered turn binding and expire on competing interaction. No release/status change from an ungrounded keyword. Native integration, broad held-out conversations, actual film and independent character fidelity remain open. Next: improve natural new-topic handoff and generalization with actual alternating conversations, not more isolated phrases.

Full regression: 656 tests passed in 89.493 s; 106,411 prior historical controls unchanged, one earlier non-dictionary referent fixture explicitly skipped. No default or production change.
