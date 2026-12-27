# MINIMUS Expression donor: responding to a reported counterexample

2026-12-27, 1:10 PM CT wake. Baseline 2653acec7f28cbf447b79f238bf2334edc39a318, pinned tree 7d7252139ffff745c6604758eb2a0ff355bb80cd. Restored exact selected source blobs and previous evidence. Main 853b84dee286e708c7080e04e2ff82b157ed8685, handoff ba1ea86e30b281e0515f6ba74e5541926d07f57c and integration 5a0ada73cb7adb5709e697c33a7f334586f6010c checked and left unchanged. All visitor inputs are synthetic. No external inference.

## Observed failure and change
After the Doctor actually delivered a requested standard of evidence or hypothetical example, a visitor's concrete, relevant claim was treated as an unmatched request. For example, the Doctor asked to see the dated laboratory notes if the sponsor made the decisive observation. The visitor said, "The sponsor made the decisive observation himself." Baseline: "Which part do you want my opinion on?" Candidate: "If he made the observation himself, I have no quarrel with the name. Let me see the notes; the distinction is quite important." The claim is now relevant testimony, not verified evidence. No automatic concession, fabricated event, change in conviction, or commitment.

Fixture SHA-256 aa61ea3bc6831e327d30843b6a4439105b2fbcdb84fc9dc5639357203faa6747. Frozen before baseline observation and implementation. 66 visits, 342 matched turns per arm: repairs 78 to 54, with 24 specific, conditional responses, 12 repeated requests still repairing with changed wording, 306 exactly unchanged (mode and elapsed time excluded). All 42 complete adverse/control visits unchanged: quoted, question, negated, compound, pivot, wrong topic, no preceding proof. Zero model calls. Six separate response-contingent visits (36 turns per arm) produced six relevant responses and a different subsequent visitor turn, repairs 12 to 0. This is not twelve matched improvements; the final prompt changed by arm. Original authored lines by the experimenter; no independent human voice ratings.

Separate post-implementation challenge: six novel ordinary paraphrases, deliberately not used for tuning, produced generic repairs in both arms (36/36 turns exact). For instance, the report that an independently observing person got the same numbers did not trigger the new route. This is an explicit coverage failure; no broad semantic generalization claimed. Exact inputs and both transcripts retained. Do not report 24/24 as broad quality.

## Portable mechanism
Opt-in mode hybrid-integrated-counterexample-offline and pure counterexample(raw, topic) in pach_counterexample.py. On actual criterion/hypothetical example delivery, set a one-turn actor/topic/turn/reply witness. The witness qualifies only a single explicit, topic-compatible reported claim, consuming itself before ordinary routing. It never overrides an existing response or a model call, and clears after any next turn, including a pivot or repeat. It does not treat the previous hypothetical or current claim as a real observed event. Trace includes visitor_claim, claim_source=visitor_statement, basis_reply, basis_evidence_kind, verified_fact=False, assent_inferred=False, commitment_created=False, durable_preference=False. The Doctor can give conditional credit, ask for corroboration, or identify the missing implication without automatically agreeing.

MINIMUS integration: represent the finite conversational affordance as a previous delivered expression id, topic, actor and turn bound to an explicit visitor claim. Return an authored conditional reply, leaving the knowledge/Noesis and Mnemosyne admission rules responsible for subsequent verification and belief revision. Preserve the original public history. Data table can be expanded for other topics; no claim of generalized semantic extraction. Do not turn it into an automatic belief update or force the visitor to continue arguing. No C99 integration yet.

## Grounding
- [TADS 3 conversational nodes](https://www.tads.org/howto/t3conv.htm), ConvNode documentation at lines 558–588, read in this wake: special responders are accessible only at an active location and ordinarily expire when the conversation veers away. The finite witness implements the same functional distinction without importing TADS code or text.
- [David Hume, An Enquiry Concerning Human Understanding](https://www.gutenberg.org/files/9662/9662-h/9662-h.htm), Section X, first part, paragraphs 88–89, primary historical text read this wake: testimony can bear different evidential weight depending on corroboration and circumstances. Used as a period-available epistemic inspiration, not evidence of the Doctor's canonical personal beliefs, and no borrowed dialogue.
- Prior donor review from the exact baseline includes actual ChatScript/Wilcox, ALICE/AIML and PARRY source/license references; review again on the fourth substantive cycle, not a claimed new film review. McClelland cue sheet remains a seek lead. No audiovisual verification or broad human conversation gate.

## Reproduce
```
python evaluation/pach_visit.py --mode hybrid-integrated-challenge-evidence-offline --cases evaluation/evidence/2026-12-27-counterexample/cases.json --output baseline.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-counterexample-offline --cases evaluation/evidence/2026-12-27-counterexample/cases.json --output candidate.jsonl
python evaluation/evidence/2026-12-27-counterexample/adaptive.py baseline
python evaluation/evidence/2026-12-27-counterexample/adaptive.py candidate
python -m unittest discover -q
python evaluation/evidence/2026-12-27-counterexample/replay_controls.py
```
560 tests passed locally. Original source and raw transcripts preserved. Historical replay 7274/7274 exact. One incompatible legacy referent fixture is listed in regression.json.

Next: after a conditional response, see whether a visitor actually supplies corroborating source information or abandons the topic; avoid a conversational mechanism that treats source labels as proof. Prioritize a real ordinary interaction defect over expanding this narrow authored bank. Human voice assessment and the 85% independent broad gate remain outstanding.
