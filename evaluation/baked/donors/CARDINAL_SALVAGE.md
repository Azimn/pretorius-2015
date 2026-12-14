# Cardinal salvage inventory, December 13, 2026

Owner directive: continue Pretorius 2015; Chirpy Septimus is suspended. Salvage useful mechanisms, not the platform. Parent: donor intake 03f407267353387ee3636cf4213028470f2f7fc3 (Pilot 20 parent 9b869507b36ed4a105179b87a3d0eefe8dc70469). Production and suspended donor unchanged.

## Opinion2: inspected and adapted
Original Cardinal reference: https://github.com/Azimn/chirpy_Septimus/tree/a43f0cf3cc21c406a4acd60428d53c44c15f5947/chirpy/response_generators/opinion2
Converted reference: https://github.com/Azimn/chirpy_Septimus/tree/fed403cbdf935f7997b7b780119c3c7eec08611d/chirpy/response_generators/opinion2

- state_actions.py: Action, State, AdditionalFeatures, next_state, fill_state_on_action. Explicit last action, user sentiment history, reason usage, completed entities. Examined. Existing Pretorius bank_topic, bank_used, public_thread and actual selected history already cover part of this; no duplicate state imported.
- opinion_response_generator.py lines 183-205, 207-237, 336-388: distinguish supplied reason, filter used reasons, constrain action space before choosing policy and utterancifying. Adapted locally at 12f5c241dc33bc10a662da1f2fc324ca82456fb8.
- utils.py LikeRegex/DislikeRegex: reason marker separate from stance. Adapted for direct disagreement and only recognized existing topic-bound reason; not broad sentiment inference or CoreNLP service.
- constants.py and short_soft_disagree_policy.py, one_turn_agree_policy.py, two_turn_agree_policy.py, disagree_switch_agree_policy.py: examined. Fixed agree/disagree trajectories and sentiment inversion are not appropriate as automatic character opinions. Do not import those wholesale.
- utterancify.py: converted transitions inspected; evaluate against original templates and conditional availability before transfer.
- test/integration_tests/opinion.py: examined interruption, neutral, disinterest and already-supplied reason cases. New native tests cover reason-aware challenge and grounded unused explanation, repetition, release and unrelated/quoted controls. Paired runtime probes and test runner supplied. Fixed probes not independent or fresh visitor conversation.

Implementation: pach_opinions500.py existing native turn path, no new response bank or separate selection subsystem. In direct contextual disagreement, use existing substance-specific rejoinder if the reason matches. Otherwise do not guess. On bare challenge, use a dedicated unused challenge response first or an unused authored explanation where available. Existing guards and contextual routes remain first. This is a narrow adaptation, not general semantic argument comprehension.

Dependencies: native offline Python standard library and existing authored bank. No remote service, SQL, neural model, or donor dependency. Donor is AGPLv3; source license https://github.com/Azimn/chirpy_Septimus/blob/a43f0cf3cc21c406a4acd60428d53c44c15f5947/LICENSE . This implementation is a local adaptation of the observed behavioral mechanism, not a verbatim source transplant. Preserve provenance; review licensing compatibility before production merge. Donor intake data remains segregated.

## Remaining ordered inventory
1. Opinion action selection: verify CI and examine paired actual replies, then fresh response-led visit; test whether reason history can support a second meaningful exchange without forced agreement. Do not tune against frozen tests.
2. Conditional state and entity tracking: inspect selected/nonselected generator state updates, compare native public_thread and interruption/resumption. Transfer only missing behavior.
3. Repair: inspect rejection/complaint/clarification mechanisms, targeted question recovery.
4. Social and emotion: compare original acknowledgment and personal issue machinery with converted text, preserve privacy and character independence.
5. Topic transitions and treelets: inspect stateful transitions, actual resumption and topic rejection; avoid fixed trajectories.
6. Composition and variation: examine templates, context-aware combination and register.
7. Selective candidate eligibility/ranking: test one demonstrated gap, no gratuitous ranking layers.
8. Verify current inventories and reuse existing opinion/declaration/biography/graph assets; maintain evaluation split and exact logs.

Status: implementation and test sources staged on isolated branch. Full runtime evidence pending CI; local GitHub clone fails DNS. No promotion or conversational improvement claim before actual replies are reviewed. Maintain hourly work without modifying the suspended donor schedule.

## December 14 continuation: reported argument and speaker correction

Verified CI run https://github.com/Azimn/pretorius-2015/actions/runs/49372081737 at 90b1539bfb3df8886e1eac014cb68969eb7d398b. Actual paired traces: reported quotation now retrieves the existing context_1 reply about evidence of consistency; following question about her argument still returns a generic repair, as does explicit correction of speaker ownership. Both lose bank_topic. Direct reason and window interruption controls remain grounded, zero calls in these traces. Indirect paraphrases remain unresolved. These are fixed regression traces, not a fresh interview.

Complaint donor examined in original a43f0cf3cc21c406a4acd60428d53c44c15f5947 and septimus-conversion: chirpy/response_generators/complaint/complaint_response_generator.py, identical blob d8ea3255e667bd7a7fe877a8059849a7dd031c98. Distinct misheard/clarification routes adapted as a narrowly scoped native ownership correction; generic complaint classifier and external services not imported. Local new acknowledgment is original inferred character speech, not a film quotation. Existing authored explanation selected for a subsequent explicit verdict request. Eligibility requires previous actual context reply and matching visitor argument/report or immediately delivered correction, preserves topic and avoids repeat explanations. Adapted and integrated in research candidate; tests added, runtime verification pending. No donor source copied. AGPL provenance and license review remain above.

Next: inspect paired correction and reported verdict traces, including negative controls. Then broaden only demonstrated indirect-report failures and conduct fresh response-conditioned interview before any promotion. Remaining social, reciprocity and entity-transition items above are unchanged. No production merge, donor mutation or schedule change.

### Verified result

Implementation 6b978b7de186fa190da9e24466c9110a984246a2: CI https://github.com/Azimn/pretorius-2015/actions/runs/49411935857, artifact 16818316880, comparison job 152089300952. 28 tests passed. In the actual candidate trace, "What do you make of her argument?" now receives "The defect in the instrument may be considerably more faithful than the experimenter." Explicit correction "No, that was her argument, not mine." receives "I beg your pardon. I shall not take it for your opinion." The following "What do you think of it?" retrieves the same authored reason in that separate session. All three turns retained the active topic, unlike 90b1539b. Direct disagreement, release, negated and unrelated controls and window explanation remain intact. No runtime model calls in these traces. Status: adapted, integrated in research, tested on fixed probes; not independently validated or fresh adaptive interview. Remaining substantive failure: indirect report "My colleague thinks repeated readings prove the instrument is sound." still falls through to repair and loses the topic, followed by unrelated reading invitation on the follow-up. Next bounded task: assess general indirect paraphrase recognition using existing authored semantic mechanisms, not benchmark-specific phrase matching; then run fresh response-conditioned evaluation. Local git ls-remote cannot resolve github.com; CI provides actual runtime evidence. Original pilot head 185a895b35886222c567f32be405fc947e5a90e8 also verified as the paired transfer workflow commit.
