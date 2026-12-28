# Observation versus interpretation: bounded offline conversational donor

2026-12-28, baseline 7fb48774807bada3311965fe6d986f81f43026c7 (694 source/fixture blobs verified before editing). No changes to production, native MINIMUS, or earlier modes.

A visitor can now distinguish a disagreement in reported observations from a disagreement in explanations of an agreed observation, or say that the distinction itself is unknown. Previously the actual offline reply was "Which part do you want my opinion on?" in all 216 positive form/context combinations. The new reply gives a different next investigative step for each case. It treats the distinction as visitor testimony, not verified evidence; no change to beliefs, world, commitments or agreement. A single immediate verification question can be answered, after which the receipt expires. Exact prior delivered comparative reply and same actor-local chain are required.

Reusable interface: `pach_observation_dispute.ObservationDisputeVisit(Individual(), actor).turn(text)`, opt-in `hybrid-integrated-observation-dispute-offline` through evaluation/pach_visit.py. Trace includes first/competing/comparison/basis turn IDs, visitor statement, reported basis and explicit false verification/mutation flags. MINIMUS Expression can use this as an example of a narrow classical state-bound response seam, not a new authority or organ. Source dependence and dispute basis remain independent distinctions; no automatic inference from one to the other. This version supports either as immediate follow-up, not a chained two-axis comparison.

Frozen 468 tracks (216 positive, 252 negative/fresh/expired), 8,964 matched actual replies per arm. 432 generic repairs replaced (216 basis, 216 verification); 8,532 exactly unchanged, zero model calls, 8,964 CLI replies matched. No negative track changed. All three unfamiliar paraphrases in the six response-contingent development visits still failed; the other three reused covered forms and worked where baseline did not. Subsequent gin question preserved. These are authored development controls, not independent voice or broad generalization qualification.

Run from repository root:
```
D=evaluation/evidence/2026-12-28-observation-dispute
(cd "$D" && sha256sum -c freeze.sha256)
python "$D/replay.py" baseline > "$D/before.jsonl"
python "$D/replay.py" candidate > "$D/after.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-observation-dispute-offline --cases "$D/cases.json" --output "$D/cli.jsonl"
python "$D/compare.py"
python "$D/adaptive.py"
python -m unittest discover -q
python "$D/replay_controls.py" > "$D/controls.json"
```

Raw archive parts concatenate into transcripts.zip; verify raw.sha256. Opinion/voice judgment is author-aware; no claims of human, film audiovisual, native MINIMUS, cold persistence, or major release qualification. Next: test combined source dependence and observation/interpretation follow-ups in adaptive fresh visits, or generalize ordinary forms with conservative exclusions. The last actual historical donor review (source-dependence receipt) remains applicable: Wilcox topic responders and PARRY contextual replies, ALICE previous-output binding. Period reasoning from Mill, System of Logic Book III, approximate generalizations; no copied script dialogue.

Source grounding checked this cycle: [Mill, A System of Logic, Book IV chapter I, Of Observation and Description](https://www.gutenberg.org/files/27942/27942-h/27942-h.htm), especially his distinction between perceptions and inferences (not an imported reply). This motivates separate proposed inquiries. [Bruce Wilcox, Suzette: The Most Human Computer](https://chatscript.sourceforge.net/Documentation/Suzette_The_Most_Human_Computer.pdf#page=7) describes rejoinders enabled by immediately preceding output. Here that mechanism is made actor-bound and exact-receipt-dependent; code and dialogue are original, no donor code copied.

Final regression: 646 unit tests passed, 91,867 prior fixture turns exactly unchanged, one older non-dictionary referent probe skipped (recorded in controls.json). The before/after raw transcripts and adaptive visits are preserved verbatim in the archive. No action needed from Jay.
