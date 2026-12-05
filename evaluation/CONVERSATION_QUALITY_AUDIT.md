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

### First executable authored reference: 90-turn review

Actual portable run: https://github.com/Azimn/pretorius-2015/actions/runs/47474937357, completed successfully. The test exercised original RiveScript 1.15.0 with the 35-event Python checkpoint as a comparison. It is a public development suite, not an independent fidelity study. The smoke assertions verify actual poetic and irreverent replies. They do not certify quality. Examples of actual remaining failures:

| Input | Previous context | Actual portable reply | Diagnosis |
|---|---|---|---|
| Go on. | He explained why he altered his ledger. | Which matter would you have me continue? | Local rejoinder interrupts the original story; no route from the clarification back to the remaining gambit. |
| Why don't you replace it? | He described his chipped cup returning to its place. | I am afraid I have not quite followed you. | Missing idiomatic contextual trigger, despite possessing the appropriate authored rejoinder. |
| What would you like to drink? | Previous cup topic ended. | I cannot say that I know. | Common form of an offer is absent. |
| Do you have a wife? | Opening question. | I cannot say that I know. | Ordinary paraphrase of marital status is absent. |
| You're rather vain. | He declined to discuss his private love life. | I cannot say that I know. | Social appraisal not matched; insufficient variation around the adjective vain. |
| Is that better? | He contrasted Henry's assembly with his growth methods. | I cannot say that I know. | Comparative reference to previous statement missed. |
| Go on. | After that generic answer. | Which matter would you have me continue? | Context was lost after failure. |
| No understand. | He told a hungry interlocutor to eat. | I shall say it more simply. | Announces repair instead of performing it. |
| Why? | He asked the visitor's objection. | To which remark do you refer? | Does not explain why he asked the question. |

Revised authoring actions: add natural paraphrase families for common intents; explicitly attach continuation of a story after a relevant clarification; answer comparison and why questions about the preceding line; perform repair rather than promise repair. Added a second public diagnostic set of 23 exchanges. Avoid inferring a general comprehension capability from matching a new trigger. Prefer human reviewer judgments and truly unseen conversations after this correction cycle.

Positive contrast: the same runtime accepted tea, described his occupation, initiated an ambition topic, responded to a concise interlocutor in short phrases, expressed theological irreverence and recited original poetry. These were actual outputs, but foreseeable probes. His earlier persona should not be claimed as migrated or learned.

ChatScript 13.4 run https://github.com/Azimn/pretorius-2015/actions/runs/47474886681 reached script compilation and reported one explicit pattern error in control.top: why_not was occluded by why. Reordered the alternatives, removed the duplicate curly apostrophe variant, and queued a clean compatibility retest. No native dialogue success claimed from the compiler alone.

### Verified repair pass

Run https://github.com/Azimn/pretorius-2015/actions/runs/47475144020 completed successfully (113 exchanges, 17 conversations). Actual revised replies, not authored expectations:

| Prior failed input | Actual revised reply |
|---|---|
| Go on. (after explaining ledger correction) | Kappel produced a ruling pen, and the page acquired two columns: intentions and results. |
| Why don't you replace it? | Why replace a perfectly serviceable object? |
| What would you like to drink? | A little gin would be very agreeable. |
| Do you have a wife? | No. I have never found the arrangement necessary. |
| You're rather vain. | I dare say. I should be a poor advocate for my work if I had no enthusiasm for it. |
| Is that better? (Henry's assembly vs growth) | I should prefer to compare the results before awarding a prize. |
| Go on. (after comparison) | I am told that his creation survived the fire. That is a most interesting circumstance. |

Additional diagnostic variants also executed: "Have you a wife?", "Which is better?", "Why not buy a new one?", "What keeps you occupied?", and "What can I pour you?". These are tailored development cases selected with the new rules in mind, not genuinely held-out evidence. They establish local repairs, not generalized semantic competence. The use of RiveScript previous-response patterns still makes story continuity fragile under unrelated interruptions. The standalone reference has no durable learning or acquired memory. Human free-form conversation and blind quality review remain necessary. The 14.1 source-build workflow 47474886738 installed the required headers and compiled the engine, then encountered the same why-not rule-order error as 13.4. The pattern correction is committed; both native retests remain unverified at this entry.

### Native engine verification and comparative quality audit

The corrected expanded scripts compiled and executed on both official ChatScript 13.4 (https://github.com/Azimn/pretorius-2015/actions/runs/47475144033) and source-built 14.1 (https://github.com/Azimn/pretorius-2015/actions/runs/47475144019). Both jobs completed successfully. All 43 corresponding authored replies were textually identical. This removes engine release choice as an explanation for the observed differences on these particular prompts; it does not establish equivalence on all inputs, or superior quality. The 113-turn portable reference uses independently authored trigger coverage, not identical rules, so differences are confounded by authoring and routing.

Actual native failures and proposed corrective work:

| Input | Actual native response | Diagnosis / next action |
|---|---|---|
| Why? (after interests) | To which remark do you refer? | Missing local explanatory rejoinder; write a response grounded in his preceding assertion. |
| I see. | I am afraid I do not follow you. | Ordinary acknowledgment treated as a comprehension failure. Add acknowledgment routes, without making every acknowledgment force a story. |
| Good night. | I am afraid I do not follow you. | Common farewell failed. Inspect multiword token matching and rule precedence. |
| Do you have any friends? | Yes. Sit here. | Plain-speech topic captured a normal-register question; narrow the short-utterance patterns and test plural/canonical matching. |
| Go on. (after ledger opening) | I am afraid I do not follow you. | Native topic/gambit continuation failed. Trace active-topic and rejoinder selection before adding more content. |
| Did you admit Lenz was right? | I am afraid I do not follow you. | Existing authored answer was not selected under this formulation; broaden responder pattern and verify routing. |
| The telescope is damaged. | I am afraid I do not follow you. | Existing instrument material did not match; test word canonicalization and topic keyword routing. |
| Why do you think that? (after living-clock answer) | I am afraid I do not follow you. | Context-bound explanation missing or not selected. Add and test a rejoinder specific to the prior claim. |
| What do you like to read? | Indeed. A well-made argument is rather satisfying to read. | Recognizes reading but answers a yes/no preference rather than requested subject. Distinguish information-seeking and polar question patterns. |

Some positive native responses: occupation, interests, accepting tea, a particular view of theatre, identifying Clara, and launching the essay anecdote when asked what he would like to discuss. The native interviews were only 43 inputs and did not test the new poetic and theological routes; those were exercised by the portable control. The next experiment should test both engines on equivalent authored routes and new paraphrases, with conversational interruptions and explicit listener-register variation. Keep 14.1 as the latest official version; retain the pinned 13.4 build as a reproducibility control. No compelling evidence yet that downgrading improves conversation. No architectural expansion or full lifetime replay is justified by this result.

### Adult adversity conversation review

Run https://github.com/Azimn/pretorius-2015/actions/runs/47475601845 completed 151 actual portable exchanges, including 38 new inputs about dismissal, poverty, grief, failed experiments, indulgences and resentment. The console smoke test also passed. Examples of actual output:

| Input | Actual output | Review |
|---|---|---|
| Would you go back? (after dismissal account) | To be granted permission to do what I have done without it? No. | Answers from an established grievance, rather than a generic prompt. |
| Do you miss him? (after the key anecdote) | Yes. | Appropriate short response; avoid adding ornate explanation to every expression of grief. |
| I'm sorry for your loss. | Thank you. | Ordinary acknowledgment. |
| I thought cigars were your weakness. | A separate weakness, surely. I am afraid the arithmetic is against me. | Intentional contradiction and recurring joke. |
| Were you ever too poor to buy gin? | Certainly not. There were winters when I was considerably more interested in coal. | Defect: combined opposite-polarity questions, giving a contradictory opening. Split the triggers and add explicit regression assertions for both forms. |
| Why? (after saying the faculty dismissed him) | The letter of dismissal arrived in an envelope thick enough to contain a very good argument. It did not. | Evades cause of dismissal. Keep the humorous envelope anecdote but provide a reason first, and connect that answer to the next gambit. |

New writing is fictional adult biography, not film canon or proof of acquired experience. These probes were designed around the authored routes, so the success of a narrative is local evidence, not proof of unrestricted conversation. Keep variations in register, length, sincerity and humor. Do not reduce every hardship to a moral lesson or a clever aphorism. The user specifically permits adult adversity while retaining the previously established ethical childhood boundary. Latest corrections are committed; rerun results must be inspected before claiming resolution.

### Natural conversation baseline, before next repair

Frozen probe definition: commit 227852c57dc0ce549c5a65c9194e98fb09ce8ef5; run https://github.com/Azimn/pretorius-2015/actions/runs/47476155455. 59 inputs, seven conversations, all executed. This deliberately probes everyday language rather than authored questions alone. Not a blind evaluation. Actual failures included greeting with a title ("Good evening, Doctor." => "I cannot say that I know."), interruption ("Before you go on, may I pour you a little wine?" => "I am afraid I have not quite followed you."), resumption ("Now, where were we?" => "I cannot say that I know."), story repetition (the teacup opening repeated verbatim even after completion), ordinary subjects ("Have you ever been to Paris?" => "I cannot say that I know."), and emotional ambiguity ("I'm sorry." during grief => "Think nothing of it."). The existing archive actually supplies a Paris visit and music experiences. These are weaknesses of trigger coverage, conversational bookkeeping and choice of social act, not evidence that another cognitive organ is needed.

Repair: broaden ordinary speech patterns using the interpreter's own alternatives and optionals, write distinct affective and ordinary-life replies, use a small native RiveScript continuation variable for five existing narrative sequences so a brief aside need not destroy the narrative, acknowledge an already-told story instead of automatically replaying it, and explicitly close it when the speaker abandons the subject. No new cognitive runtime. The new social material adds 73 direct patterns and 10 explicit contextual routes. Some provide multiple original lines. The tests may still expose collisions and inappropriate state persistence; review actual outputs rather than rely on script syntax. Previous hardship polarity corrections verified at run 47475691303 (152 exchanges); native 13.4 and 14.1 builds passed at runs 47475691255 and 47475691266 respectively. The 43 native probes still missed acknowledgments, farewells and story continuations.

### Verified natural-conversation repair

The revised run https://github.com/Azimn/pretorius-2015/actions/runs/47476435809 completed all 59 original natural probes. Four exact generic responses (I cannot say that I know; I am afraid I have not quite followed you; What precisely do you mean; Which matter would you have me continue) occurred 46 times before repair and zero times afterward. This measures repaired public trigger coverage, not naturalness, human ratings, or generalization. The full previous 152-turn regression suite https://github.com/Azimn/pretorius-2015/actions/runs/47476435834 also passed; every corresponding reply was textually identical to run 47475691303. Console smoke test passed. Actual revised examples: title-bearing greeting gets "Good evening. Do come in."; after a wine interruption, "Now, where were we?" resumes the dismissal narrative at Kappel packing the crate; the cup story is not automatically repeated after completion; Paris answer identifies the 1867 visit, followed by a relevant rejoinder; sympathy after the key anecdote gets a context-sensitive acknowledgment. The new rules are tailored to this failure set. Remaining risk: fragile paraphrase matching, unrelated interruption and stale bookmark, repeated canned material, overconfidence in emotional or social interpretation. Added four fresh conversations (25 turns) to probe the already committed revision without additional tailoring. Results must be reviewed separately from the repaired 59 probes.

### Fresh phrasing challenge: generalization remains poor

Run https://github.com/Azimn/pretorius-2015/actions/runs/47476535153 completed all 84 inputs. The additional 25 inputs were written after the rules had been committed, and no further matching rules were added before testing. 19 of these 25 returned one of the four exact generic responses, including the appropriate request for clarification after an explicitly abandoned story. This is not a failure rate from independent or representative sampling. The contrast with zero generic outputs on the repaired 59-turn set shows that local repair must not be confused with broad conversational competence.

Actual fresh failures: "Doctor, have I come at a bad time?" -> "I cannot say that I know."; "Would it be an imposition if I stayed?" -> "What precisely do you mean?"; "Did Henry stand up for you?" -> "I cannot say that I know."; "What gives you the right to create a living being?" -> "What precisely do you mean?"; "You remind me of a priest." -> "I cannot say that I know." The story bookmark did correctly resume at Kappel packing the crate after an unmatched gin interruption, and an explicit subject exit cleared it. This is a narrow functional success, not a general conversational-quality claim.

Next Wilcox pass: group natural utterances by pragmatic intention, canonicalize conventional phrases, expand reusable semantic concept sets and sentence-form variations, and use active topic plus rejoinders to disambiguate them. Prefer matching intent families over accumulating exact answers to the challenge set. Use the now-working native ChatScript engine for its semantic patterns, parse and topic mechanisms; do not create a new parser or cognitive organ. Test each family with multiple novel positive and negative examples, including polarity and ambiguous contexts. Author more natural material about obligation, moral objections, companionship, and deflecting or revising a subject. Freeze this fresh challenge as a regression control. A convincing open conversation remains unproven.


### Native semantic-family comparison

Both ChatScript 13.4 variants executed the identical 155-input public suite in https://github.com/Azimn/pretorius-2015/actions/runs/47478032016. Original expanded control preserved, candidate in authored/semantic. No new cognitive subsystem. Three tracked generic responses (I am afraid I do not follow you; Which matter would you have me continue; To which remark do you refer) occurred as follows:

| Probe group | Inputs | Expanded | Semantic |
|---|---:|---:|---:|
| Original interview | 43 | 16 | 10 |
| Natural conversation probes | 84 | 73 | 42 |
| Family/polarity probes | 28 | 22 | 5 |
| Total | 155 | 111 | 57 |

These are reply-form counts, not conversational quality scores. Some generic replies are appropriate; non-generic replies can be wrong. The new cases were authored by the developer with the concept families in mind, not independent blind validation. Compare actual replies, including negatives and context, rather than interpret a count as intelligence.

| Input | Actual expanded | Actual semantic | Interpretation |
|---|---|---|---|
| Professor, am I disturbing you? | I am afraid I do not follow you. | Not at all. Do come in. | Question type + intrusion concept. |
| May I fetch you some brandy? | I am afraid I do not follow you. | Certainly. Very civil of you. | Offer and beverage families. |
| The microscope is not broken. | I am afraid I do not follow you. | Good. Then the difficulty may lie elsewhere. | Explicit negative precedes damage pattern. |
| The experiment did not fail. | I am afraid I do not follow you. | Good. What did you establish? | Polarity distinction. |
| Do you have any friends? | Yes. Sit here. | A few friends, yes. I prefer their company to that of a great many acquaintances. | Prevented inappropriate plain-speech routing. |
| What authority have you to make a creature? | I am afraid I do not follow you. | I should distinguish the right to investigate life from a claim of ownership over the thing one produces. | Moral objection family, original interpretation. |
| That is not a compliment. (after priest remark) | I am afraid I do not follow you. | I had not entirely mistaken your intention. | Contextual rejoinder. |

Actual remaining defects: "My trial failed." failed to match (trial absent from research concept); "The apparatus." consequently had no rejoinder. Multiword continuation forms ("Go on", "Carry on", "Where were we") failed despite the single-word "Continue" working. The same issue affects greeting with title, acknowledgments and some exits. Do not assume why from source alone: inspect actual tokenization and rule traces using the upstream debugging tools. "Have you ever been to Paris?" failed while "Did you travel to Paris?" matched, showing that grammar coverage remains incomplete. Some new replies are overly polished or presumptive; the source-based performance guide still governs authoring. Native variant does not yet incorporate all portable social-topic material.

Reference methods and tools: Wilcox's 2011/2013/2014 publications on concepts, canonical matching, reuse, story wrappers and verification; A.L.I.C.E. symbolic reduction as a complementary precedent; PARRY's topic-centered personal contribution. Inspected pinned Harry simplecontrol and childhood rule-reuse example (no childhood content reused), and Quibble's question/discourse-act routing. Do not import quibbles indiscriminately. The upstream ChatScript debugging manual documents :prepare (tokenization/tagging/marking), :testpattern, :testtopic, :verify and :trace. Prefer these to speculative regex patches. Next pass: use compiler/runtime diagnostic tools on multiword forms and broaden positive/negative variants of the proven semantic families. Maintain fresh, unmodified candidate challenges separately from repaired inputs. No claim of unrestricted conversation, mature fidelity, or superiority over award winners.


### Source-based diagnostic pass

Run https://github.com/Azimn/pretorius-2015/actions/runs/47478447390 successfully executed fixed :prepare, :testpattern and :testtopic commands against the isolated semantic 13.4 server, followed by 155 dialogue inputs. Actual :prepare replies: "I see." -> "OK"; "Good evening, Doctor." -> "good evening , Doctor"; "Go on." -> "go on"; "Carry on." -> "Carry on"; "Never mind." -> "never mind". These are tokenization outputs, not proof of matching. :testpattern and :testtopic frequently returned command text rather than match verdicts; inspected pinned SRC/testing.cpp and found it logs the match result to USERLOG. Subsequent harness prints these logs. No claim of a successful pattern verification before inspecting them. Added :verify pattern for authored #! examples. Restrict the debug commands to fixed test strings in loopback CI, normal server uses nodebug; production native bridge still rejects user colon commands.

The new dialogue variant follows the preference tables and reusable rejoinders described in the Wilcoxes' papers. It is a separate candidate, preserving semantic, expanded and portable. Eighteen original preference subjects, generated native responders and explicit shared why rejoinders, plus 21 conversational probes with least-favorite polarity and reciprocal questions. Correct the normalized OK acknowledgement, explicit story control phrases, and title punctuation; check whether these changes actually work in native runtime and avoid replay after exit. No claim of generalization or authorial fidelity from compilation alone.

### Preference-table execution, first candidate

Run https://github.com/Azimn/pretorius-2015/actions/runs/47478590293 compiled and executed both 13.4 controls on 176 identical inputs. Tracked generic forms: 77/176 semantic baseline vs 56/176 preference-table candidate; prior 155 inputs 57 vs 55, 21 new preference probes 20 vs 1. These probes were created with the table in mind, not independent held-out evidence. Actual outputs include distinct favorite and least-favorite food answers, dislike of books that demand admiration for their author, preference for cats and a contextual why answer, preference for Paris and a contextual explanation. "I hate gin." still produced "I am afraid I do not follow you." The table answers personal questions, but reciprocal reactions to the visitor's tastes remain incomplete. Do not conflate the first preference run with the subsequent normalized phrase repairs in commit 53422da113dc8eb4553bb7fb18956ba121134822. The latter is a separate retest. Next use the documented reaction-table technique to handle expressed visitor preferences, ask only reciprocable questions, and inspect fresh inputs and actual film fidelity.

### Verified phrase repair and scale decision

Run https://github.com/Azimn/pretorius-2015/actions/runs/47478697549 passed both 176-input native comparisons. Tracked generic replies: semantic 77, first preference candidate 56 (previous run), repaired candidate 33. Actual acknowledgments ("I see." -> "Quite."), title greeting, "Never mind", "Go on", "Carry on" and "Now, where were we?" worked on tested stories. Unimplemented teacup narrative still failed to continue, and multi-sentence acknowledgment followed by exit could advance the story rather than honor the exit. Do not treat 33 generic replies as a complete error count. User requests faster progress. Adopt batch authoring and scope CI as documented in AUTHORING_SCALE.md; retain frozen comparisons and fresh challenges. No new conversational material in this process-only change.

### Bulk donor batch 01: verified comparative execution

Run https://github.com/Azimn/pretorius-2015/actions/runs/47481817450 compiled and ran both native controls on the same 220 inputs. Of the three tracked generic reply forms, the baseline produced 70 and the donor candidate 44. On the original 176 inputs: 33 -> 32, and all corresponding replies except the gin preference reaction were identical. On the additional 44 developer-authored probes: 37 -> 12. This is local coverage, not an independent quality rating or generalized comprehension result. The batch adapted 108 distinct source coordinates and 108 distinct responder patterns from ten MIT Quibble files, plus 31 listener reaction rules and two rejoinders. No source character outputs copied. The remaining 1,879 raw donor declarations are not validated runtime rules.

Actual successes: "I hate gin." -> "How fortunate for me. There will be rather more of it left."; "You are deflecting." -> "Very possibly. I had not intended to discuss that particular matter."; "Where were you born?" -> "Ingolstadt, in Bavaria."; "What makes life worth living?" -> "There are things still to discover, people whose company is agreeable, and a great many evenings I should not care to have missed." followed by a relevant why rejoinder. All executed, not predicted.

Actual defects: "I do not hate tea." -> "Then perhaps coffee would be more agreeable." (unordered preference matching misreads negation); "Do not change the subject." -> "By all means. We need not remain upon it." (existing closure rule intercepts before the donor repair); "I love poetry." -> generic (positive reaction lacks love); "Can you tell me a secret?" -> generic (pattern coverage/normalization needs verification); "Are you quite certain?" and several other fresh forms still fail. A generic request for clarification after an explicit exit or missing subject is not necessarily an error. Fix negative intents before closure/rejoinders, narrow reaction patterns to ordered first-person statements, add modest paraphrase families, and test 12 further polarity/context probes. The corrective commit has not yet executed at this entry. Do not enable all donor patterns indiscriminately.


### Natural conversation gate, user critique

The user observes that the showcased exchanges all feel scripted. Accept this as a direct qualitative failure, not something negated by the fallback reduction. The full donor transcript at https://github.com/Azimn/pretorius-2015/actions/runs/47481817450 reveals the evaluation problem: case 27 jumps from birthplace to teachers to number of friends to secrets to sleep to life's meaning. These are deliberately selected tests, not a sustained natural encounter. Case 0 answers the interests question but immediately loses its own assertion when asked "Why?". Case 12 contains a convincing brief expression of grief, followed by failure on "We don't have to talk about it." The selected successful pairs conceal these breaks. Even relevant, fluent replies can sound overly finished and aphoristic.

Keep the fixed probes as mechanical regressions, not demonstrations of personality. For the next authoring batch, write complete social situations and alternative paths first, with ordinary speech, unfinished thoughts, concrete details, replies without punchlines, occasional initiative, natural refusals and register shifts. Use the Wilcoxes' gambits, responders, rejoinders and narrative topic control to implement these; avoid another cognitive subsystem. Do not default to wisdom, debate, or an interview. Characteristic repetition is permissible; identical canned anecdotes in unrelated contexts are not.

The next quality test must be a continuous free-form exchange with the actual running engine, where each visitor turn is chosen only after receiving the previous reply. The interviewer may be a human or a separate AI used solely for testing, without access to rule patterns or intended responses. Freeze candidate and preserve the entire transcript, including awkward silences represented in text, missed references, failed turns, conversational initiative and repairs. Compare with full PARRY and other accessible predecessor conversations, and use the film as the voice target. Do not cherry-pick pairs to establish naturalness. Report no independent rating until one exists. No mature fidelity claim based on this gate alone.

The corrective donor run https://github.com/Azimn/pretorius-2015/actions/runs/47481987930 passed 232 inputs on both controls (tracked generic replies 78 versus 38). Observed corrections include "Do not change the subject" -> "Quite right. We have not finished with it.", and "I do not hate tea" -> "I see. That is not quite the same as disliking it." This verifies routing repairs, not spontaneous dialogue. No new conversation runtime or live unscripted interview was executed in this audit pass.


### Scene-based conversation comparison: naturalness gate remains open

Run https://github.com/Azimn/pretorius-2015/actions/runs/47482976091 succeeded for both ChatScript 13.4 variants, 291 inputs each. Tracked generic replies fell from 77 to 45. Prior 232: 38 to 34; additional 59: 39 to 11. Only twelve of the earlier 232 corresponding replies changed. The new batch contains 8 situations, 8 gambits, 69 responders, 57 rejoinders and 7 gambit entry routes, with 134 distinct spoken lines. These are developer-authored scene probes, not free-form tests. The last eight inputs were deliberately different phrasings, written without additional matching rules. Seven returned generic replies in both variants. Do not tune that fresh subset and then describe it as independent evidence.

Read full conversation case 31 (evening): the new response to concern about tiredness is "Do I? I've been at this since breakfast." Its rest rejoinder works. Supper and more bread work. The compound aside "Just a moment. May I fetch you some wine?" fails in both variants. Case 32 (failure) carries visitor disappointment into an appropriate disclosure, but "Can you replace it?" fails after the crack reply: the second follow-up loses the reference. Case 33 (exhibition) correctly follows movement, praise, fear and withdrawal, but "Why?" after naming the melody loses the local thread. Case 34 (private life) gives a plain "Yes." to whether he has loved anyone, then reserves his privacy, but "I did not mean to pry." fails. Case 35 (bereavement) is notably shorter and less polished, yet this is an author-selected conversation. Case 36 (religious disagreement) sustains a coherent dispute and explicit exit with an outburst followed by restraint. All of these are actual executed transcripts, not independent reviewer judgments. Preserve them without cherry-picking success as a quality claim.

Remaining quality and routing risks: context-insensitive use of authored physical actions in a text-only fictional scene; broad scene rules can intercept unrelated statements; the existing reply to a permission question may claim a fictional action that is not enacted by a world simulation. Do not equate such statements with world execution. The familiar failure of indirect expressions persists: "Forgive me, I've called rather late.", "I thought you could use some company.", and "Let her rest." all return generic replies. Continue semantic reduction and topic-aware short utterance handling using the indexed source material, not merely more exact prompts.

Additional donor survey: Rosie 10,390 category declarations in eight examined files, not unique distinct utterances; Aiden CC BY-SA and Rosie mixed GPL/LGPL notices are reference only. RiveScript 85 MIT example triggers imported as an inactive pattern index. ChatterBot corpus reviewed as conversational data, not an award-winning bot. Film scene descriptions and Morris primary criticism reopened, Young discussed via a secondary source and bibliographic record. Full audiovisual and independent human reviews remain outstanding. New interactive mode is committed but not separately verified. No additional runtime edits in this audit commit.

### Adaptive late visit: fallback timing and follow-up repair

See [full baseline and candidate conversations, matched replies, and next action](evidence/2026-12-05-adaptive/README.md). Narrow candidate; the naturalness gate stays open.

### Carry the thread: adult visit and theatre

See the [native matched run and unedited adaptive interviews](evidence/2026-12-05-carry-the-thread/README.md). Better on supported continuations and recurring humor; free-form generalization and character believability remain open.

### Donor-context pass: taking a visitor’s hypothesis seriously

Read the [full 404-turn matched comparison and fresh challenge](evidence/2026-12-05-donor-context/README.md). Previous-output conditioning and bounded topic resumption worked on selected cases; broad pragmatic understanding and film fidelity remain open.
