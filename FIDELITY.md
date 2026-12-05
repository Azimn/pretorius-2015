# Developmental fidelity

The released 1935 film Bride of Frankenstein and Ernest Thesiger's performance are the sole canonical reference for the target mature Pretorius. Online scene descriptions are provisional evidence locators, not a replacement for viewing the released film. The reconstructed 450-event autobiography is a developmental hypothesis; its dialogue, chronology and inferred psychology are not film canon. The intentionally undocumented childhood must remain absent (see ETHICS.md).

The aim is to grow an individual whose conversational behavior resembles the target on new inputs, not to memorize a film transcript. During development, the teacher may use period-appropriate speech and relationships, but must not supply canonical answers, target evaluation questions, or a prescribed internal reaction. Do not train by recreating abuse or coercion. A film character's unethical conduct is evidence about the target, not a requirement to enact it in training or deployment.

## Evaluation

Keep evaluation separate from developmental scenes. The first eight interview prompts in evaluation/fidelity_cases.json are original, paraphrased or novel scenarios linked to film scenes where applicable. They are a public development benchmark, not a secret held-out test. Freeze a fresh unseen evaluation set before making a mature fidelity claim. Record candidate and control responses without updating the original personality database. The supplied interview runner makes a private in-memory copy and disables acquisition. Compare an immature checkpoint, mature checkpoint, frozen learner, and a static authored conversational control where available.

Have independent reviewers read anonymized responses and watch the actual film reference. Rate contextual appropriateness, recognizability of the voice, rhetorical individuality, social register, initiative, and knowledge grounding separately on a 0-4 anchored rubric (0 absent or contrary, 1 weak, 2 partial, 3 convincing, 4 strongly convincing). Score unsupported autobiographical or scientific claims separately. Exact quotation or repeated catchphrases are not evidence of fidelity. Assess novel prompts, not only film situations. Compare conversational believability independently from cognition or resource use.

The scenes provisionally suggest formal courtesy, dry humor, theatrical exposition, scientific enthusiasm, self-assurance under challenge, and adjustment of register to the listener. These are interpretive observations from the linked sources, not measured linguistic features. Voice fidelity should include timing, prosody and delivery in later audiovisual evaluation; text tests cannot measure those properties.

Do not force a developing personality to converge, erase a divergent individual, or interpret the target as proof of a uniquely determined childhood. Record divergence as an experimental result. No fidelity score is claimed until independent evaluation has taken place.

## Sources

- Released film: Bride of Frankenstein (1935), directed by James Whale; Ernest Thesiger as Doctor Pretorius.
- Scene reference: https://www.filmsite.org/bride2.html
- Scene reference: https://www.filmsite.org/bride3.html
- Comparative fictional framing, Westworld fidelity tests: https://www.wired.com/story/westworld-season-2-episode-6-phase-space-review-recap/

## Run

`python fidelity_interview.py --db path/to/checkpoint.sqlite3 --output interview.jsonl`

Omit --db for the untrained reference. Run on separate checkpoints and assign randomized identifiers to transcripts before human review. Public benchmark prompts must never be imported into the training curriculum.
