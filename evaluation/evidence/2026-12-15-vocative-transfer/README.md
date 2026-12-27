# Vocative transfer diagnostic, December 15, 2026

Baseline `5b4e952cba9dfa90e8cd3c0ba482b7db63679b24`. Evidence only. Same offline visit runtime in both arms, not a new engine mode. No inference calls. No human ratings or audiovisual review.

**Question.** Was yesterday's failure specific to the loaf, or do ordinary comma-delimited forms of address disrupt unrelated responder families? The author froze the exact fixture before running either arm. One single-sentence, terminal “, Doctor” is removed from the input in the intervention replay, not from any submitted history. This is an intervention on input, not production normalization. The cases are matched constructions made from previously known topics and some known follow-up wording, not unseen adaptive visits.

**Result.** Ten moves from generic repair to substantive, context-bound replies across baking (1), acoustics (4), optics (3) and instrumentation (2), plus one ordinary acknowledgment of a topic closure. The instrument still missed “The same result” and “Does that settle it?” after hearing the report and asking about repetition. The kitchen report itself still received a generic repair, even though the end of the sequence now linked the cooling suggestion to the result. Quoted, third-person, compound and negated controls did not gain new replies. Closure was recognized and the subsequent ellipse did not reopen the subject.

On 360 prior controls, the intervention altered two inputs but zero replies. This is principally a sparsity check, not strong evidence against side effects. The untouched runtime also re-passed 276 tests and the previous 360-pair regression. These checks are distinct from qualification of conversational naturalness.

[Wilcox et al., *Suzette*](https://github.com/ChatScript/ChatScript/blob/9f5eec4736ba22bd992a6498c1e0052e2a795125/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md) treated topic-specific follow-up as an alternative to generic repair; this experiment tests whether supplying a cleaner report restores that handoff in existing authored responders. [ChatScript license](https://github.com/ChatScript/ChatScript/blob/master/license.txt). No donor source or dialogue transferred. The existing kitchen line uses [Beeton, 1861, §§1702–1703](https://www.gutenberg.org/cache/epub/10136/pg10136.html), not new historical claims.

**Decision.** Keep the probe rather than rewriting input before dialogue state sees it. Whole-input replacement could erase verbatim transcript evidence and change salience, clause or speaker interpretation. Next, compute a separate recognition-only view, preserve the utterance in history and evidence, and test on a fresh improvised visitor in each of at least two domains, with embedded quotations and named third parties as guards.

Reproduce from repo root with Python 3.12.16:
```sh
D=evaluation/evidence/2026-12-15-vocative-transfer
sha256sum -c "$D/cases.sha256"
python "$D/probe.py" "$(mktemp -d)"
python -m unittest discover -q
```
Raw replies and trace metadata are in both JSONL files; elapsed times are incidental and not a speed claim.
