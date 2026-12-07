# PACH real model qualification, stage 1

Starting point: composition commit c34a48b3fabc408f41a6be13835a366066d0fe31. The Windows and Linux developmental test jobs both succeeded in run 47592616633; Linux logs show 82 tests passed (including nine composition tests), and the 450-event smoke replay completed. These are functional regressions, not conversational ratings.

The pilot Ada Merrow transcript shows the same issue repeatedly: the visitor explicitly said the draught stops when the door shuts, yet the model asked about its nature again and then asked if it stops entirely. The next conversational improvement needs to address correction uptake and answered-question continuity rather than adding broad keyword fallbacks.

The new workflow runs actual pinned Qwen and Gemma locally on public standard Linux CI runners, with one inference thread as specified in the pilot. Model-only, retrieval, original hybrid and composed hybrid replay the untouched 24-turn pilot; two hybrid modes also replay a new 24-turn fixed holdout. The new prompts were authored before any subsequent correction handling and are frozen in this commit. They are author-selected, not blind human evaluation. Prior pilot and composition source are unchanged. The workflow fails on model digest mismatch rather than silently comparing a different model. Timing cannot be compared directly across machines. Raw transcripts, version, CPU and model manifests are uploaded; automated summaries report mechanical metrics only. No model is used to grade its own answers. No native comparisons rerun by this workflow; use existing native evidence as historical control only.

Use these traces to inspect each actual reply and separately rate full responsiveness, ownership, voice, initiative and repair. Next implement narrowly grounded correction and repetition handling and repeat same arms, then freeze new unfamiliar dialogue for qualification. Do not treat a fixed replay as an adaptive conversation or a fidelity claim. No new real model results at time of commit; workflow pending. No changes to training, historical archive or identity.

First workflow run 47594598600 failed before any jobs were created. Suspected invalid runner context at job-level environment; moved the temporary model directory assignment into the install step via GITHUB_ENV. This diagnosis and rerun remain unverified.


Run 47594638923 created both jobs and passed focused unit tests. Both stopped at the runtime checksum parser (`no properly formatted checksum lines found`), before inference. Use the exact SHA-256 asset digest returned by the GitHub release API for Ollama v0.40.3, https://api.github.com/repos/ollama/ollama/releases/tags/v0.40.3. Keep checksum verification mandatory. New execution pending.
