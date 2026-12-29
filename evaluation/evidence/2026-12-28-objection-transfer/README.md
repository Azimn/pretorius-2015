# Ordinary objections across six actor-owned reasons

Dec 28, 2026, 11:10 PM CT scheduled wake. Baseline 57e012fa6464499cb7282d03d64dd823b0d6a51e. Isolated opt-in donor research; no MINIMUS native integration or production changes.

The previous cycle solved one objection form for genteel coercion but missed two ordinary adjacent phrasings. This cycle froze 12 new objections spanning all six already authored reason/challenge pairs, plus matched controls, before running the baseline CLI. All twelve objections and their requested criteria were generic repairs in the baseline.

The new opt-in ObjectionTransferVisit reuses the existing delivered-reason binding and immutable authored challenge and proof lines. A compact contrast-marked assertion grammar is scoped to the actual topic, checked only for a single standalone statement, and cannot establish a fact or assent. No new canonical claims or character opinions. The existing one-turn/one-use and actor-local custody is unchanged. This is narrow compositional phrase coverage, not a semantic parser.

The [Wilcox Suzette design paper](https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md), reread this run, distinguishes statement and question syntax and context-specific rejoinders; the mechanism here retains those distinctions rather than discarding punctuation or matching global keywords. Existing original hypothetical examples and period character material are reused, not newly sourced or presented as film quotations.

## Executed results

- Actual CLI, 84 matched visits, 276 turns each, 24 repairs replaced (12 objections and 12 subsequent evidence criteria), 252 full normalized rows unchanged. All 72 negative/control visits unchanged.
- New response-contingent probe: for each of the six topics, a novel combination within the grammar reached the existing rejoinder and hypothetical example. Six further ordinary paraphrases outside the grammar still failed. Both arms have 48 turns; the next visitor turn depends on actual response route, so these are not matched follow-up prompts. Zero model calls. The author knew the implementation.
- Example: "But the sponsor provided the funds." -> "Let him have the credit for financing it, by all means. I am not convinced that a receipt is a scientific paper."
- Unsupported: "He paid every penny of the bill." still receives a generic repair.

## Reproduce

```sh
p=evaluation/evidence/2026-12-28-objection-transfer
(cd "$p"; sha256sum -c freeze.sha256)
python evaluation/pach_visit.py --mode hybrid-integrated-coercion-challenge-offline --cases "$p/cases.json" --output "$p/before.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-objection-transfer-offline --cases "$p/cases.json" --output "$p/after.jsonl"
python "$p/compare.py"
python "$p/fresh.py" > "$p/fresh.jsonl"
python "$p/replay_controls.py"
python -m unittest discover
```

Raw transcript files in the published evidence are xz-compressed; restore with xz -dk. The comparison ignores only mode labels and timing, not response traces.

MINIMUS Expression donor: reuse ordinary_objection(raw, topic) only after the same visitor's delivered reason with a matching turn, actor and topic receipt. Reuse the protected challenge/criterion transition as a distinct action, not a global language trigger. Python-only, no asserted C99 parity.

Next: test broad novel visits with less predictable wording and heterogeneous topics before investing further in these six bounded patterns. Do not infer independent human, film, model, or end-to-end native qualification.

Broad regression: the original two response-contingent cohorts (not fresh holdouts) were replayed on both actual classes with 240 turns each. All normalized rows were identical; both had 117 repair-pattern matches, zero meta-pattern matches and zero model calls. This does not improve broad conversation quality or qualify the release gate. See broad-metrics.json and complete transcripts. The next investment should focus on those live repair clusters rather than continually expanding this already bounded topic list.

Broad failure triage (repair-pattern matches, not a quality rating): 40 replies to declined/unanswerable questions, 27 new-topic openings, 27 rephrasings after repair, 12 challenges, 11 closures. The 27 openings represent repetitions of seven subject cards, not 27 unique gaps. Particularly useful next controlled work: acknowledge a visitor who is tired and ambivalent about conversation without demanding they formulate a problem, then respect a decline and allow a new topic. The original cohort repeats that missing ordinary social opening five times. Use new held-out fatigue and quiet-company phrasings, including medical and quoted negative controls, rather than training directly to the old script.
Full regression: 682 unit tests passed in 151.204 seconds.

Full historical replay: 138,839 compatible older string-input rows re-executed in both arms, every reply and normalized trace identical. One structured referent probe remains outside this replay and is named in historical.json. No hidden regressions in the covered controls.
