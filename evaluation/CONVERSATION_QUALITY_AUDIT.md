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

## December 4 follow-up: independent predecessor comparison and engine blockers

The following are selected actual failures, not constructed examples. Source: historical PARRY comparison https://github.com/Azimn/pretorius-2015/actions/runs/47472005849 . The 35-event Python checkpoint is the developed control, with learning disabled. PARRY is a different character; these comparisons concern conversational function rather than whether Pretorius should imitate PARRY's personality.

| Input | Actual Pretorius | Actual PARRY (case normalized) | Diagnosis and next authoring action |
|---|---|---|---|
| What do you do for a living? | I cannot say that I know. What do you mean? | I work at Sears. | Missing self-disclosure: write specific occupation answer variants and associated interests. |
| What interests you? | I should prefer not to guess. What is it? | I enjoy horseracing. | No personal topic repertoire; provide enduring preoccupations as speakable material. |
| Tell me more. | Well then, what aspect interests you? | I went to the track at Bay Meadows a while back. | No preceding proposition to elaborate; add short ordered anecdote gambits with context-dependent continuation. |
| Would you like some tea? | I cannot say that I know. What do you mean? | Well, I don't know. | Neither handles hospitality convincingly here. Write direct accept/decline responses; distinguish offer from factual question. |
| I brought a book. | May I ask what you intend to do with a book? | So? | Both miss the social move. Use acknowledgment and follow-up appropriate to a gift or conversational object. |
| Never mind. | That is unfamiliar to me. Tell me about it. | Anything else? | Topic abandonment misclassified as unfamiliar fact; end the thread. |
| What would you like to discuss? | I cannot say that I know. What do you mean? | I went to the track at Bay Meadows a while back. | Lacks initiative; allow selected character concerns to start a topic. |
| Goodbye. | Goodbye. Do call again. | I used to go to the track every week. | Existing Pretorius succeeds; PARRY overcommits to its preferred subject. Keep exits and do not make all questions pivot to the character's obsessions. |

These diagnoses are based on the actual responses, not proof of a particular unobserved internal failure. The next iteration is writing and testing conversational routes, not adding an organ. In addition to the established naturalness dimensions, inspect whether the mature voice can sustain dry wit, theatrical arguments, anger at theological prohibition, poetic observations, reserve, affection and plain ordinary speech. Do not make profanity or poetry universal defaults. A recognizably situated brief reply may be better than a brilliant irrelevant line.

### Native execution status

- 14.1 bundled build: runs 47473212680 and 47473372095, internal build exit 4 even with file list present; the observed symptom is consistent with file lookup, but its underlying cause remains unresolved.
- 14.1 interactive compiler: run 47473954527, timeout before verified map; no dialogue.
- 14.1 source build: run 47474284686, fatal missing curl/curl.h; compilation did not reach authored topics. Added libcurl build dependency. This does not resolve earlier compiler errors by itself.
- 13.4 official release is a distinct compatibility candidate, pinned to 8ff9006b5ddee13a067a39285ba50744f6ba7089. No claim it is superior. The latest official release and master are 14.1 (May 6, 2024). https://github.com/ChatScript/ChatScript/releases
- RiveScript Python 1.15.0 portable comparison uses the original existing interpreter, not a new cognitive engine. First run 47474886674 failed importing six; pinned the upstream six dependency. This is a narrower linguistic reference, not a full ChatScript port. Raw transcripts, not merely positive test assertions, are the next gate.

### Revised development approach

Preserve the 13-packet baseline; expanded native repertoire combines 29 subject packets, 86 gambits, 253 responders and 204 rejoinders (543 entries). The portable reference has 219 direct triggers and 483 contextual triggers; many entries reuse the same authored lines. Neither inventory is evidence of improvement. New fictional adult anecdotes are authorized, while the film remains the sole canon. No new childhood or abusive developmental scenes. Maintain the existing learner as a separate control. New public probes test theological disagreement, poetry, private relationships, ordinary offers, conversational repairs, and interlocutor-specific plain speech. They are development probes, not a held-out or blinded assessment. Do not tune the final quality benchmark on them.
