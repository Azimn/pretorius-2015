# First integrated handoff cycle: ordinary declarations

**Experimental; no promotion.** Baseline `ba1ea86e30b281e0515f6ba74e5541926d07f57c`, the integrated handoff tip. Initial [CI execution](https://github.com/Azimn/pretorius-2015/actions/runs/47710759620) and [original raw artifact](https://github.com/Azimn/pretorius-2015/actions/runs/47710759620/artifacts/16013037521) are separate from this fresh local reproduction. No open issues or PRs surfaced when starting. Prior standalone evidence/retraction branch remains a separate control.

## Observed baseline

The full local integration suite passed 174 tests. The existing runner executed 2,395 replies across five real offline arms, zero calls. Integrated baseline was 287/479 repair, including 235/240 on the two reused visitor cohorts. The remaining five were partial composed openings. A discussion of a violinist got a generic repair followed by another even after the visitor gave a reason. A visitor reported a long day and later explicitly corrected the implication of illness; neither got a relevant response. The failed replies returned control to the visitor instead of treating a declaration as a conversational move.

## Implemented experiment

Opt-in `hybrid-integrated-ordinary-offline`: original topic packets for (1) first-person fatigue with or without a greeting and (2) an invitation the visitor feels obliged to accept. The first offers a seat or a moment's quiet. The second distinguishes an invitation from a duty and can take up a short-note suggestion. Rejoinders are limited to adjacent compatible turns and available only after the active packet's public reply. A clear closure, question, unrelated turn, or existing social act releases the packet. A quote, speculative/negated form, or competing question does not get reduced to a topic keyword. No action receipt, state acquisition, biography, unsolicited initiative, LLM, world change, or new architecture.

Direct source check: pinned PARRY restoration `c2fdf40ec98ceee72d056867582c29cab791a6df`, `parry.py` `answer/answer1/answer2/ansvar`; active topic gates follow-up, and exhaustion falls through. Pinned ChatScript 13.4 `8ff9006b5ddee13a067a39285ba50744f6ba7089`, `RAWDATA/HARRY/childhood.top`; inspect how gambits, subordinate rejoinders, and independent responders differ. We borrowed the machinery of context, not the lines, subject matter, or biography. For voice, the released-film text index suggests practical courtesy and register shifts (P03 and P05/P06). No fresh audiovisual playback, no film lines copied, no hypothetical response represented as an execution.

## Results

| Actual offline evaluation | Integrated control | Opt-in packet |
|---|---:|---:|
| Fixed development diagnostic (24 turns) | 14 repairs | 6 repairs |
| Reused bounded cohorts (240 per arm) | 235 repairs | 235 repairs |
| Model calls (264 per arm) | 0 | 0 |

`fresh.json` SHA-256 `795eb88eacc0a58fb4b638122943f0eed6366082887873c076001586507b9480` was written before implementation but is author-known and informed a closure/wording refinement. Not independent, not a held-out acceptance set. Nine selected replies engaged the intended move in manual nonblind inspection, replacing eight repairs and one generic partial welcome. Do not treat that inspection as an independent voice score. For example, when a visitor says they feel obliged to accept, Pretorius says, “An invitation needn't amount to a summons.” When the same visitor suggests a note, he says, “Yes. A short refusal is kinder than a long excuse.” Quoted, negated and third-person fatigue controls did not trigger the packet, but abstaining did not make the inherited reply relevant.

The **generalization result was negative**: none of the 240 reused adaptive inputs hit the new packet. A separate seven-turn live assistant-led glass-engraver visit confirmed the problem. A compound long-morning report received the chair, but she then mentioned both resting and a workroom disagreement and got a stock repair. Even rephrasing the later invitation with a connective fell through. He also missed a compound request to change the subject. The live test was not used to tune the candidate. This is evidence to improve segmentation and contextual coverage, not to lower the quality bar or add generic replies. No human, fidelity, or 85% claim. Fixed comparison and live traces are included; the cohort traces are reproducible with the command below.

Regression: reran the unchanged five-arm runner after implementing the candidate; all 2,395 visitor inputs, public replies, visitor decisions and trace values except elapsed timing were identical. Full suite 180 tests (six new). A separate actual ChatScript 13.4 native run on the same 24 new fixed turns (pinned engine above, compiled 2015 scene control) gave 14 stock confusion replies. Four farewells and three welcomes were appropriate, but the same other line was used three times, including on a denial of fatigue. It is a distinct native control, not an inference ablation. See native-fixed.jsonl. No native changes.

## Reproduce

```bash
python3 -m unittest discover
python3 evaluation/pach_integrated_compare.py --output /tmp/pach-baseline-replay
python3 evaluation/pach_compare_summary.py /tmp/pach-baseline-replay
python3 evaluation/pach_ordinary_compare.py --cases evaluation/evidence/2026-12-06-pach-ordinary/fresh.json --output /tmp/pach-ordinary
python3 evaluation/pach_compare_summary.py /tmp/pach-ordinary
python3 evaluation/pach_visit.py --mode hybrid-integrated-ordinary-offline --output /tmp/pach-live.jsonl
```

**Next:** bound two independent moves in a turn. Reply to the part Pretorius understood without pretending to have answered its neighbor. Preserve an opened thread across a compatible aside; respect a genuine pivot, explicit closure and unresolved direct question. Freeze fresh compound declarations and alternatives before editing. Re-test this negative adaptive result and run fresh adaptive visits without requiring the visitor to repeat the whole utterance. Do not expand personality questionnaires or add deeper cognition in response to these failures.
