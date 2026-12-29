# Pretorius 2015, ordinary explicit testimony returns

Dec 28 2026, 8:10 PM CT scheduled donor increment. Pinned branch baseline 434fe538b23adfa4293e7d7985c002dd58390a8c, canonical main 853b84dee286e708c7080e04e2ff82b157ed8685, shared integration 5a0ada73cb7adb5709e697c33a7f334586f6010c and handoff ba1ea86e30b281e0515f6ba74e5541926d07f57c unchanged. No native C99 or production integration. All visitors synthetic, no personal data.

## Observed problem, not a third stack

The latest actor-local two-suspension runtime accepts only very narrow explicit wording, even when the original question and actual two-axis testimony release are held. We froze 168 new author-aware recombined visits before editing. This is a practical ordinary phrasing defect: all 72 intended returns missed; 60 are generic repairs and 12 select a different or context-free authored opinion. Example: “Can we go back to what the witnesses said about discovery named for its sponsor?” returned an authored opinion about patronage rather than the actual witnessed accounts.

A standalone opt-in ReturnPhrasingVisit uses full-clause parsing with a unique exact topic in the existing BANK, not fuzzy retrieval. The original parser remains the default in the legacy modes. No new storage, no larger stack, no source/evidence changes. The first candidate with ordinary return grammar alone recovered 60/72 but the bank semantic route intercepted the other 12. We retained that failure trace and exact parser-only source. The second candidate suppresses only a competing semantic opinion match on a single standalone explicit return when the exact actor-local release chain is currently eligible (either latest valid receipt within eight turns, or earlier with both valid chains and exact contiguous span). This happens before the bank emits speech or mutates its opinion state. Normal parent behavior decides everything else; no fabricated agreement, observation, source independence, commitment, opinion or world change. Exact topic/custody is checked again in the original downstream handler. Third inquiry not added.

Source: [Wilcox and Wilcox, Suzette, 2011](https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md#design-issue-topics), actual text revisited Dec 28, emphasizes topic state, appropriate rejoinders, and return after interruption. Preserve the visitor's explicitly named topic rather than treating all overlapping words as an invitation to give a new opinion. [Jevons, Principles of Science (1883), pp. 386-388](https://www.gutenberg.org/files/74864/74864-h/74864-h.htm): observations and the confidence justified by their concurrence are distinct. The existing authored conditional testimony replies retain the distinction; no new source text imported. Film canon unchanged, no audiovisual claim.

## Actual results

168 frozen visits, 6,246 actual turns per arm (baseline, first parser-only candidate, final), 6,102 exact response/trace rows in final vs baseline, 60 generic return repairs and 12 context-free opinions replaced; 72 following verification repairs replaced, without an evidential upgrade. Correct explicit return: 0/72 baseline, 60/72 parser-only, 72/72 final. All 96 negative or original-phrasing control visits exact: quotation, negation, compound request, unknown topic, missing history, intervening uncertainty, expiry and prior canonical phrasing. Actual CLI parity 6,246 rows. Six additional recombinations of different existing blocks with previously unused formulations, selects prior topic only after actual release receipts: 0/6 baseline, 6/6 candidate for return plus status. Both arms zero residual model calls; no independent human, film, or broad generalization qualification.

Candidate answer to the earlier sponsor-inquiry request: “Ah, the earlier question. If they came from one source, two accounts are no substitute for a second observation. We were concerned with their explanations of the observation. Neither account has been established.” Subsequent verification: “No. We have returned to the earlier testimony, not established its truth.”

## Reproduce

```sh
p=evaluation/evidence/2026-12-28-return-phrasing
(cd "$p"; sha256sum -c freeze.sha256)
python "$p/replay.py" baseline > "$p/before.jsonl"
python "$p/replay.py" candidate > "$p/after.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-return-phrasing-offline --cases "$p/cases.json" --output "$p/cli.jsonl"
python "$p/fresh.py" > "$p/fresh-results.jsonl"
# Preserve or decompress the original parser-only trace to initial-after.jsonl for comparison.
xz -dk "$p/initial-after.jsonl.xz"
python "$p/compare.py"
python "$p/replay_controls.py" > "$p/historical-metrics.json"
python -m unittest discover
```

All actual raw dialogues are provided as losslessly compressed .xz files. Use xz -dk to restore for replay comparisons. The initial returned parser source is archived separately; final candidate adds only preflight precedence for proven named suspension. See exact regression/metrics files for testing. This is bounded engineering work, not evidence of character-level final acceptance. Next: adaptive ordinary conversational probes outside the testimony pipeline, or a source-witness paraphrase only if it is a verified live miss. No further stack expansion without demonstrated need.

Final regression: all 672 unit tests passed in 184.828 seconds. Historical executable fixture replay preserved 131,814 turns exactly; one incompatible legacy referent-probe fixture is explicitly listed as skipped in historical-metrics.json. The four targeted tests passed separately.
