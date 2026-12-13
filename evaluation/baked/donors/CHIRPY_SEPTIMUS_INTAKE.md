# Chirpy Septimus donor intake v1

Source: Azimn/chirpy_Septimus at fed403cbdf935f7997b7b780119c3c7eec08611d (septimus-conversion). Original comparison: a43f0cf3cc21c406a4acd60428d53c44c15f5947. Target parent: Pretorius 2015 Pilot 20, 9b869507b36ed4a105179b87a3d0eefe8dc70469.

## Completed
The companion JSONL contains 15 exact, distinct changed response texts with their original visitor strings, source lines, pinned blob, contextual conditions, exclusions and source licensing. Every pair was compared with the same key in upstream main; all 15 differed. A normalized substring scan of the existing master utterances file returned zero exact hits; this is not a semantic duplicate check. These are authored candidates, not a transcript or teacher training result. None is automatically activated. Do not interpret the original needs_prompt flag as a valid instruction in the target runtime.

## Transfer queue
1. Direct requests, self-description, humor and feedback: staged in v1. Review character facts and semantic duplicate matches, then run a donor/no-donor ranking comparison on fresh scenarios. Keep frozen benchmarks unchanged. Do not fit until the split and candidate licensing review are recorded.
2. Music: inspect music/treelets/handle_opinion_treelet.py and related template files. Preserve distinct positive, negative, uncertain and frequency-conditioned reactions. Explicit topic refusal is not the same as a negative opinion. Exclude claims of daily listening unless grounded. Preserve follow-through rather than importing disconnected lines.
3. Family and personal matters: inspect neural_chat/treelets/familymember_treelets and personal_issues/response_templates/response_components.py. Keep listener permission, respecting refusal, and correction; reject invented kinship, generic repeated repair and unsupported memories.
4. Opinion and initiative: inspect opinion2/utterancify.py, state_actions.py and policies. Reuse the concepts of asking reasons, disagreeing, and switching topics after uptake. Never assert recall without actual history; avoid boilerplate follow-up questions.
5. Science, food and ordinary hobbies: inspect categories/categories.py, food/food_helpers.py and neural_chat/treelets/generalactivities_treelet.py. Review entity era, character ownership, and grounded preferences. Exclude modern personal experiences and unsupported first-person anecdotes.
6. Examine source integration tests as candidate regression examples, not training data, and keep original prompts quarantined from fresh evaluation.

## Boundaries
No Chirpy runtime, neural checkpoint, Elasticsearch, entity linker, service or routing code imported. The source repository's own progress notes distinguish source-level checks from full-stack conversation quality. No claim that its conversion ran well. No changes to source repository, production, existing research control or timer.

Donor repository LICENSE is GNU Affero General Public License v3. Source license: https://github.com/Azimn/chirpy_Septimus/blob/fed403cbdf935f7997b7b780119c3c7eec08611d/LICENSE . Preserve source attribution and applicable terms. The staging data is segregated pending review of compatibility and rights before production redistribution or merge. No runtime quality result or independent validation claimed.
