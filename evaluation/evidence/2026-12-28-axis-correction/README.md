# Two-axis testimony correction, 2026-12-28

Baseline: 2879286621f229c8727803c6f8ae0fa0cabf516a, isolated research/dot-pach-ordinary-dialogue-01. 710 selected source/control blobs verified against tree 5d0375bfbb25c4968a5b13412862f35a364919ce. Main and separate integration branch unchanged.

Hypothesis: when a visitor explicitly corrects one axis immediately after Pretorius delivers a combined source-relation/dispute-basis assessment, preserve the other axis and keep testimony unverified. This uses immediate-output-bound rejoinders from the [ChatScript user's manual](https://chatscript.sourceforge.net/Documentation/ChatScript_User_Manual.pdf#page=10) and the distinction between independent testimony and repeated testimony described by [Mill, A System of Logic](https://www.gutenberg.org/files/27942/27942-h/27942-h.htm). Original dialogue; no donor text imported. No audiovisual review.

Runtime adapter: `pach_axis_correction.AxisCorrectionVisit(Individual(), actor).turn(text)` or CLI mode `hybrid-integrated-axis-correction-offline`. On a prior delivered pair, reuse the existing bounded recognizers with an explicit correction prefix, check exact actor, original paired responses and consecutive turn indices, change only named axis. One adjacent verification rejoinder declines to turn the correction into evidence. No direct persistent belief, world or commitment write; unrecognized moves fall through. Device-local runtime only, no model.

Frozen 96 visits, 1,584 turns per arm. Actual matched baseline and candidate: 48 repairs replaced (24 corrections and 24 verification answers); 1,536 rows exactly preserved, including all 72 quote/expiry/fresh negative scenarios. Actual opt-in CLI 1,584 replies match the Python API. 24 correction traces preserve the uncorrected axis, deny verification, and preserve unresolved status. Source question and competing reports are retained. Example:
- Visitor: Actually, the witnesses made separate observations.
- Baseline: Which part do you want my opinion on?
- Candidate: Very well, let us amend that distinction. If the observations were independent, compare their circumstances. Compare the explanations against the recorded observation.
- Visitor: Have you established which account is correct?
- Candidate: No. Your correction alters the inquiry, not the evidence in our hands.

Fresh response-contingent development: 3 of 6 alternative inputs reached correction route vs 0 of 6 baseline; three unfamiliar natural phrasings failed both arms (second witness repeated the first; "No, that is not what they saw"; "On second thought..." uncertainty). Different follow-up turns are not matched metrics. This remains narrow. No independent human character fidelity, native MINIMUS, film review or release gate claimed.

Reproduce from exact baseline plus files in this commit:
```sh
D=evaluation/evidence/2026-12-28-axis-correction
python "$D/freeze.py"
(cd "$D" && sha256sum -c freeze.sha256)
python "$D/replay.py" baseline > "$D/before.jsonl"
python "$D/replay.py" candidate > "$D/after.jsonl"
python -m evaluation.pach_visit --mode hybrid-integrated-axis-correction-offline --cases "$D/cases.json" --output "$D/cli.jsonl"
python "$D/compare.py"
python "$D/adaptive.py"
python -m unittest discover
python "$D/replay_controls.py"
```
Raw archive reconstruct: cat transcripts.zip.part-* > transcripts.zip; unzip; verify raw.sha256. For MINIMUS Expression donor, expose two source-linked epistemic axes and explicit one-axis correction; ensure the host only supplies delivered turns, does not promote report to observation, and expires one-use slots. Portability requires actual dialogue integration, not just copying route names. Next: test everyday natural repair phrasings as a shared conversation mechanism, or topic release rather than expanding scripted scientific variants. 

Full regression: 653 tests passed in 124.396 s. All 104,827 prior historical control rows unchanged; one existing non-dictionary referent probe skipped and explicitly listed in controls.json. This includes the original paired testimony fixture. No default or production change.
