# Two-axis testimony, 2026-12-28

Opt-in donor: `pach_two_axis_testimony.TwoAxisTestimonyVisit(Individual(), actor).turn(text)`, CLI mode `hybrid-integrated-two-axis-testimony-offline`. Parent 2bb6089d431bcf4adc58ff312494c3e621ec8007. Exact 702 source and fixture blobs checked before editing. The previous mode and production are unchanged.

The comparison asks about both the independence of the reports and the difference between observations and interpretations. Previously, answering one axis exhausted the slot, so an adjacent second report produced an irrelevant clarification. The new visit binds both axes to the same actor, actually returned comparison and first response, then handles one verification question. The order can be reversed. It admits visitor testimony, never verified fact or inferred agreement; it does not mutate world state, opinions or commitments. The pending slot expires on the next turn, and the whole chain is validated against exact history.

Independent behavioral donor: [ChatScript User Manual, p. 10](https://chatscript.sourceforge.net/Documentation/ChatScript_User_Manual.pdf#page=10), context-bound rejoinders after a particular output. Period source: [Mill, System of Logic](https://www.gutenberg.org/files/27942/27942-h/27942-h.htm), distinct witnesses versus dependent testimony and observation versus inference. Both inform the separation and limited rejoinder; neither contributes copied dialogue.

## Actual matched outputs

216 frozen visits, 3,996 turns per arm. 144 generic repairs replaced (72 second-axis, 72 subsequent verification); 3,852 unchanged; all 3,996 CLI replies equal the direct candidate. Zero model calls. The 144 negative or expired/fresh visits had no changes. For example:

Visitor: The second account was copied from the first.
Visitor: They observed the same thing but interpreted it differently.

Prior answer to second statement: Which part do you want my opinion on?
Candidate: If the accounts derive from one source, their number proves nothing. Compare the explanations against the recorded observation.

Visitor: Have you established which account is correct?
Candidate: No. We have two distinctions to guide an inquiry, not an established result.

Six response-contingent development pairs: three alternate supported phrasings succeeded versus zero before; three unfamiliar paraphrases still fail both. All six resume the gin opinion. Raw outputs and exact non-matches preserved. Not blinded, not a generalization claim.

## Reproduce

Run freeze.py in this directory; compare freeze.sha256. Execute replay.py baseline/candidate to before.jsonl/after.jsonl. From repository root run evaluation.pach_visit as module with --mode and --cases/--output. Run compare.py, adaptive.py, replay_controls.py and python -m unittest discover -q. Raw transcripts are split ZIP parts; concatenate in numeric order and verify raw.sha256 before extraction.

Next: independent broader wording and dialogue transfer; no native MINIMUS or blind human quality result. No film audiovisual review in this run.

## Regression receipt

650 full unit tests passed (74.157 seconds); 100,831 previous trace rows unchanged, with the same one non-dictionary historical probe file skipped by the replay loader. No model calls. The two-axis tests also check actor change, replaced history, repeated verification, topic expiry, and quoted statements.
