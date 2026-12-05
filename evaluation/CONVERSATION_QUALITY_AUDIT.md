# Conversational quality audit, 2026-12-04

**Verdict: not conversationally convincing yet.** This is a qualitative developer review of actual existing logs, not a blinded human evaluation. Engineering tests, learned-rule counts and fallback rates must not be presented as evidence of conversational believability.

## Evidence

- Historical pilot: https://github.com/Azimn/pretorius-2015/actions/runs/47463916402 (316 active and 316 frozen exchanges, 35 authored scenes).
- Fidelity interview: https://github.com/Azimn/pretorius-2015/actions/runs/47463916433 (eight prompts each for the untrained and the twenty-event developed checkpoint; all eight replies were identical between them; six were "I cannot say that I know. What do you mean?" and two were "I see. How has that come about?"). These are public development cases and the checkpoint is immature, not a mature individual.
- Native comparison: https://github.com/Azimn/pretorius-2015/actions/runs/47463916369 (failed at upstream Harry build due to missing VERIFY directory, before comparable dialogues). No claim of a working native hybrid or superiority to Harry/PARRY/Rose is supported by this run.

Actual examples from the historical pilot:

| Speaker input | Actual response | Defect |
|---|---|---|
| I bought two cones of roasted chestnuts. | Was there anything unexpected about two cones of roasted chestnuts? | Ordinary social report treated as an investigation. |
| Now then, may I pour you a little wine? | Pray, what would that involve? | Offer not recognized. |
| We should finish the soup before discussing experiments. | What would be the first step? | Literal proposal handler misses the social intention. |
| I have brought your notebook. | May I ask what you intend to do with my notebook? | Misses the implication of returning an object. |
| I think Clara understands us rather well. | Have you any evidence for it? | Relationship remark treated as scientific claim. |
| It can store instruments. | Interesting. How does a cupboard store instruments? | Follow-up asks an unnecessary mechanical question. |

These examples were selected to diagnose failures, not estimate their population frequency.

## Next milestone: conversation before architecture

1. Get the pinned native ChatScript Harry and Pretorius comparison actually executing. Preserve unedited transcripts and make build or runtime failure explicit. Compare PARRY if a runnable implementation is available; do not call Harry Rose.
2. Make a small conversational corpus of ordinary, multi-turn unscripted interviews covering offers, invitations, requests, indirect speech, anecdotes, teasing, disagreement, interruptions, repair, topic changes and neutral everyday talk. Include equivalent paraphrases and novel topics. Keep development cases separate from withheld evaluation.
3. Improve pragmatic intent and sentence-level handling. Acknowledgment, direct answers, statements, refusals and natural closure should be available in addition to questions. Context-dependent rejoinders must use the actual previous output. Avoid keyword-only answers and repeating a user's words as a substitute for comprehension.
4. Give the character something specific to say: developed interests, grounded observations, characteristic humor, argument and initiative. A recurring expression can be a genuine habit; repeated irrelevant response strategies are defects.
5. Use independent human reviewers and anonymized transcript comparison for naturalness, relevance, context continuity, initiative and character voice, scored separately. Include basic factual grounding and resource use as separate measures. Do not collapse these into a single score. Record disagreement. No numerical threshold or experimental claim is set here.

No additional cognitive organ or expansion of the historical curriculum is required to begin this milestone. The thirty-five-event historical pilot should remain a regression control while conversational quality is improved. Do not train on evaluation prompts. Do not restart full lifetime simulation until representative conversational failures have been repaired and improvement demonstrated on new material.
