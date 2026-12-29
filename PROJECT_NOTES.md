# Pretorius 2015: binding project decisions and handoff

Read this file, ETHICS.md, FIDELITY.md, and evaluation/CONVERSATION_FIRST.md before each development pass. Read performance/REFERENCE.md before authoring any character dialogue. At the end of a pass, append a dated entry to the log below identifying actual changes, tests, unresolved problems, and next work. Do not silently replace prior decisions.

## Standing decisions

- The primary objective is conversational believability and recognizable individuality, not additional cognitive machinery. Conversational believability and cognitive sophistication are distinct.
- Target performance: Ernest Thesiger as Doctor Pretorius in the released 1935 Bride of Frankenstein. Film performance is the sole canonical mature reference; the 450-event archive is reconstructed developmental history, not film canon.
- Use the proven PARRY and Wilcox methods: author original spoken material first, organize it into topics, gambits, responders and rejoinders, then test in real conversations. Retain characteristic repetition and quirks. Avoid turning every utterance into an interview question. Do not add another cognitive subsystem to compensate for poor writing.
- First build a directly authored reference control; keep it separate from the developmental learner for research comparison. User clarification 2026-12-04: all extra-film biography is fictional reconstruction; new compatible adult memories, anecdotes and opinions may be authored freely. Do not require each utterance to match an existing archive event. Preserve authorial provenance in research records, not intrusive disclaimers in character dialogue. The film alone is canon. This does not change the childhood/abuse boundary or permit false claims of autonomous acquisition.
- Historical development starts September 1859. No fabricated childhood, deliberately abusive scenes, or forced internal outcomes. Mature voice resistant to casual mimicry; domain-specific selective plasticity, not a universal personality freeze. Preserve the possibility of history-grounded change. The antagonist is not a customer-service assistant.
- Keep DCC and canonical resemblance distinct. No invented SESOI or scalar genuineness score; unpublished working draft not to be copied to public repository.
- Preserve all previous implementations and archive. Do not restart full historical training until conversation quality improves. Prioritize human-readable actual transcripts and independent reviewer judgments. Engineering tests are not conversational-quality evidence.
- Proven predecessor: pinned 1972 PARRY reconstruction, RFC replay 55/62; exploratory 24-turn comparison with current Pretorius. Harry is a public example, not Rose. ChatScript 13.4 and 14.1 authored controls have executed successfully; see audit. Do not describe an authored example as runtime output.
- No claim of complete film analysis until actual released audiovisual print has been inspected. No full copyrighted dialogue in public files. Use scene references and original analysis. Separate authoring and evaluation prompts.

- User clarification 2026-12-04: adult hardship of any kind may be written into the fictional biography, including loss, poverty, professional disgrace, failure, illness, grief and difficult relationships. This is not a mandate to inflict abuse on a learner. Preserve the childhood boundary. Do not force moral improvement, villainy, or a particular psychological outcome. Gin and cigars are recurring pleasures and a contradictory joke, not evidence of dependency.

## Development log

2026-12-04: established standing decision record; reviewed prior fidelity, ethics, conversation-first and audit documents. Located released-film subtitle transcript and scene descriptions. Created scene-cluster annotation index and a small purposively selected word-count pilot, with uncertain speaker boundaries marked. Full audiovisual annotation and comprehensive speaker-attributed measurements remain outstanding. Next: author a substantial isolated reference topic bank and run actual conversation tests.

2026-12-04: reread standing notes and film reference before writing. Authored separate native control in authored/ (13 topic packets, 41 gambits, 110 responders, 85 rejoinders, not unique utterance counts). Added six public exploratory multi-turn interviews (43 inputs) in evaluation/authored_interview.py. Existing learner and history unchanged; previous regression tests passed. First native run https://github.com/Azimn/pretorius-2015/actions/runs/47473212680 failed before dialogue, with ChatScript internal build status 4. Inspected pinned SRC/scriptCompile.cpp: status 4 means build file-list lookup failed. Corrected test harness to use the verified stock file-list name in the disposable checkout and preserve USERS compiler diagnostics. No actual authored output or quality claim until successful execution. Next: inspect native output, correct rule coverage and conversational flow, then expand source-grounded repertoire, keeping audiovisual review outstanding.

2026-12-04: reread project decisions, ethics, fidelity and performance guide. Run 47473372095 failed again with internal compiler status 4 even though the build file list was present; the underlying cause is not established. Switched to the documented local :build command with fresh custom-topic map verification (run 47473954527). Reviewed archival events 431-450; drafted six late-life authoring packets in performance/late_life_packets.json (19 gambits, 43 responders, 53 rejoinders). These are staged original writing, not active rules or lived memory; dates and event IDs are recorded. Preserve the distinction between the 1899 pre-film control and the released-film endpoint. Do not import staged material into the native runtime before testing the base repertoire. No learner modifications.

2026-12-04: the interactive compiler run 47473954527 timed out after 90 seconds before a verified topic map or dialogue. Do not report successful runtime execution. Replaced interactive attempt with an explicit source-built engine in the authored workflow, absolute root/buildfiles paths, and optional file-access trace. This is an engine deployment diagnostic only, not another conversation architecture. The 115 staged late-life conversational entries remain outside the active runtime. Next verify compilation and inspect real transcripts before integrating the new packets.

2026-12-04: user explicitly authorizes expanding fictional adult biography and asks for poetic, irreverent, audacious speech. Reviewed queer film criticism (Young 1991 and later interpretive sources), and retained the film as sole canon. Expanded authored control in authored/expanded, preserving baseline. Added ten packets and three compatible fictional adult anecdotes/observations; included direct answers, argumentative and theological rhetoric, poetic language, recurring gin/cigar humor, reserve, and plain speech. Existing learner unchanged. Source-build attempt 47474284686 failed at missing curl/curl.h, before any script tests. Latest official upstream release remains 14.1 (2024-05-06); evaluate 13.4 and a portable rule-engine control rather than assume newer is better.

2026-12-04: portable upstream RiveScript control ran successfully on 90 exchanges, run 47474937357. Reviewed every output; wrote actual failures and causal hypotheses in evaluation/CONVERSATION_QUALITY_AUDIT.md. Repaired 15 direct conversational routes and 12 context-bound routes, with 23 further diagnostic inputs. ChatScript 13.4 reached compiler with one ordering error; fixed the why-not alternative and duplicate Unicode contraction in both baseline and expanded native control. No native runtime success yet. Recheck new runs and continue from actual failures, not inventory totals.

2026-12-04: revised portable test 47475144020 passed all 113 exchanges (17 conversations). Verified the seven repaired outputs in the audit and inspected new diagnostic variants. Added authored/portable/chat.py for direct human conversation, with optional JSONL logging; console smoke test added, not yet verified. 14.1 source engine compiled after dependency installation and reported the same native pattern-order error as 13.4; fix is already committed. Next inspect real native retest logs, solicit free-form conversation with the portable reference, revise awkward replies and topic coverage; do not add cognitive subsystems or claim generalized quality from tailored probes.

2026-12-04: verified both ChatScript 13.4 and source-built 14.1 compile and run the expanded reference; runs 47475144033 and 47475144019 both passed, with 43/43 identical corresponding replies. Native actual failures audited, including wrong register selection for friends, missed acknowledgments/farewells, and lost gambit continuation. Portable 113-turn run remains the stronger immediate human test candidate but rule coverage differs, so engine quality cannot be ranked from this comparison. Keep both; next fix native selection/continuation and compare new conversations with equivalent authored material. No new cognition, no claim of mature fidelity.

2026-12-04: reviewed standing notes and archive events E02-021, E11-003, E12-001, E26-010 and others; added six adult-adversity authoring packets, two compatible fictional adult episodes, 63 portable direct triggers and 114 contextual entries, plus 38 diagnostic exchanges. Integrated new material into both expanded native and portable controls; no learner modifications. Prior interactive console smoke test 47475242177 verified passed. Next inspect new transcripts for missed references, false matches, mechanical repetition and over-eloquent grief. New material and tests are public authoring probes, not withheld fidelity evidence.

2026-12-04: portable hardship run 47475601845 passed 151 actual exchanges, including 38 new hardship inputs and console smoke test. Reviewed all new lines. Found a polarity error in poverty/vice dialogue and a weak causal rejoinder about dismissal; split opposite questions, strengthened causal response and added assertions. Retest pending. No claim of independent fidelity. Native expansion is pending separate verification. Preserve concise grief, contradictory pleasures, adult adversity and ordinary dialogue; do not convert all suffering into moral improvement.

2026-12-04: verified prior 152-turn portable repair and both native 43-turn runs. Froze seven new natural conversations (59 turns) before changing rules, ran baseline 47476155455 and inspected every reply. Wrote five social/ordinary-life authoring packets, using existing archive events and two new adult fictional details. Added native RiveScript story continuation and completion variables for five stories, with explicitly interrupted-story resumption and exits; no cognitive subsystem. Logged baseline failures and next test in audit. Native repair is still separate and pending. Inspect new transcripts before claiming improvement.

2026-12-04: verified 59 repaired natural probes at 47476435809, four specific generic responses dropped from 46 to zero on this public repair set. Previous 152 regression replies identical and console smoke passed (47476435834). Added 25 fresh diagnostic inputs after authoring, with no further rules; audit their failures separately. Do not claim unrestricted conversation or film fidelity from these local results. Native version did not receive these new portable rules. Prioritize fresh language coverage and active-topic handling before full developmental replay.

2026-12-04: fresh phrasing challenge 47476535153 completed; 19/25 additional turns used one of four generic replies, including one legitimate request for clarification after a topic exit. This falsifies any broad generalization claim from the locally repaired 59 inputs. Bookmark survived an unmatched interruption and cleared after explicit departure. Next prioritize semantic concept and pragmatic intent families in the actual ChatScript engine, not one rule per test prompt. Keep portable control, unchanged learner, adult fictional latitude, omitted childhood and sole film target. No independent human quality validation or audiovisual completion.

2026-12-04: reread standing decisions and Wilcox/Harry sources. Created separate native semantic candidate using actual ChatScript concept sets, question/statement types, labeled reuse, contextual rejoinders and three native session narrative bookmarks, preserving previous reference controls. Narrowed plain-speech patterns to full short utterances. Added identical baseline/candidate execution workflow, 43 prior inputs plus 84 natural probes and 28 new family stress inputs. Use 13.4 as known compatible binary. No claim of successful compilation or conversational improvement before inspecting results. No learner change, no childhood content, no generic architecture.

2026-12-04: verified native semantic and expanded 13.4 comparisons at 47478032016, 155 inputs each. Three tracked generic forms 111->57 (original 16->10, natural 73->42, family 22->5). Actual successes and defects in audit. Concept matching handled novel beverage/offer combinations, negative experimental reports and moral objections; multiword continuations, title greetings and "Have you ever been to Paris?" remain weak. Source-verified :prepare, :testpattern, :testtopic, :verify and :trace tools available for next debugging pass; not yet executed here. User explicitly wants recurring checks and reference to successful historical systems/tools. Standing method: freeze before changes, retain raw outputs, compare paired cases, audit false positives, fresh paraphrases separately, never use fallback counts as quality ratings. Preserve previous controls and unchanged learner.

2026-12-04: reopened exact Wilcox 13.4 primary papers, Writing a Chatbot, pattern practicum and debugger docs; source notes in evaluation/WILCOX_SOURCE_METHOD.md. Native diagnostics run 47478447390 executed 17 fixed local commands and 155 dialogue inputs. :prepare I see returned OK, title greeting retained comma, other tested phrases remained separate words. Testpattern/testtopic network responses often echoed commands, not match verdicts; underlying source writes results to USERLOG. Do not claim these pattern tests passed. Added raw diagnostic user-log printing for subsequent run. Staged a separate dialogue candidate with 18 preference subjects, 108 table-derived native rules and 21 preference probes, plus normalized acknowledgement/continuation/exit patterns, trial vocabulary and several targeted conversational repairs. Explicitly bind reusable preference answers to their why rejoinders per upstream practicum. Native candidate and comparison execution unverified at this entry; prior semantic control and portable preserved. No learner change. Next inspect paired actual output, including false positives and why responses, not just counts.

2026-12-04: verified first preference-table candidate 47478590293, 176 inputs per control, new preference probes generic 20/21 -> 1/21, prior 155 generic 57->55. Actual why rejoinders and favorite/least-favorite differentiation executed; "I hate gin" remains a failure. Subsequent phrase repair 53422da is distinct and not yet verified at this entry. See audit and WILCOX_SOURCE_METHOD.md. Continue from reaction tables and real conversational evaluation; no new cognitive subsystem.

2026-12-04: verified phrase repair 47478697549: native 176-turn comparison passed, tracked generic forms 77 baseline -> 56 first candidate -> 33 repaired. Remaining teacup story and compound exit issues audited. User identifies slowdown. Adopt evaluation/AUTHORING_SCALE.md: primary native dialogue candidate, substantial topic batches, target ~1,000 distinct original utterances as next content milestone, separate counts from quality, frozen and fresh checks per batch. Scoped repeated developmental CI push triggers and expanded source-build workflow, preserved all assertions, unconditional pull-request checks for the four developmental jobs and manual dispatch. CI filter changes unverified. No new authored dialogue or learner changes in this process-only commit.

2026-12-04: user requests bulk adoption of established rules rather than incremental invention. Verified 1,987 declaration candidates across 14 MIT-licensed Quibble files at pinned ChatScript commit; extracted source-pattern index into research/rule_donors, commit 413a471, with license and dependency/context review flags. These are inactive authoring donors, not 1,987 validated Pretorius rules. Inspected public ALICE GPL, Worswick MIT supplemental AIML, Sarah native scripts (no confirmed dialogue license) and ANGie consolidation documentation; manifest distinguishes accessible from reusable. Next adapt broad conversational families in batches to primary native dialogue build with original film-guided voice, run previous and fresh probes. No third-party personality output imported, no learner changes or execution claims.

2026-12-04: first bulk donor adaptation committed as opt-in native candidate, with 108 source-linked responders, 31 original listener reactions, and two local rejoinders. Reread project decisions and donor index; narrowed risky broad patterns, preserved current native control, added 44 diagnostic inputs to prior 176. No LLM runtime or new cognitive subsystem. The comparison workflow is pending; inspect compiler output and actual transcripts, especially false-positive reactions and broad personal questions. Keep 1,987 raw donor entries distinct from adapted rules. No claim of independent film fidelity.

2026-12-04: verified first donor-batch run 47481817450, paired 220 inputs: generic 70->44, original 176 33->32 (only changed reply was the gin reaction), new 44 37->12. Actual defects audited, including negated tea preference and negative subject-change command. Corrective candidate uses ordered first-person reaction patterns and explicit high-priority negative intent guards, six paraphrase routes, and 12 further probes; retest unverified. Continue substantial donor batches once routing is checked. No learner changes or independent fidelity claim.

2026-12-04: user reports the selected response pairs feel scripted. Treat naturalness as a failed qualitative gate despite improved coverage. Reviewed full actual donor conversations; audit distinguishes isolated answer competence from sustained conversation and overly polished writing. Retain frozen tests, but require continuous unscripted interviews against actual runtime, with next prompts based on preceding outputs and complete transcripts, not selected pairs. Author situations and branching conversational material before expanding another batch. Verified corrective 232-input run 47481987930 passed both builds; generic 78 vs 38, negative topic and taste responses corrected. No live unscripted test or runtime changes in this audit-only commit.

2026-12-04: user asks to continue bulk donor acquisition and rewrite for naturalness from film and queer studies. Reopened project/performance notes, film scene descriptions, Morris article and secondary discussion of Young (full Young paper not reopened). Surveyed Rosie (10,390 category declarations across eight selected files), Aiden, ChatterBot corpus, and indexed 85 MIT example RiveScript trigger declarations with provenance. Corrected Free-AIML license ambiguity. New isolated scene-based native candidate: 8 situations, 8 gambits, 69 responders, 57 rejoinders, seven topic starts, 134 distinct spoken lines. Original character writing, no third-party response copying, no learner changes. Add 59 new multi-turn regression inputs to 232 prior inputs. New interactive mode enables adaptive human interviews with full logs; not yet run. Keep donor-batch control. Do not substitute regression success for actual naturalness.

2026-12-04: verified scene-batch comparison 47482976091, 291 inputs per variant. Tracked generic replies 77->45; previous 232 38->34 (twelve changed replies), new 59 39->11. Fresh final eight 7/8 generic in both variants; do not claim naturalness or open-domain generalization. Full case-by-case failures in quality audit. New scene responses shorter, preserve privacy, grief, ordinary social interaction and theological intensity; still need adaptive human conversation. Prior learner and source controls unchanged. Interactive mode not separately tested. Continue donor-derived linguistic reduction and active-topic rejoinders rather than adding exact prompts to the fresh challenge.

2026-12-05: verified native 404-turn donor context cycle with all 367 prior replies identical. Added short-lived subject-conditioned stance, explicit resumption and release, and initial plain vs persuasive delivery. PARRY and A.L.I.C.E. source provenance and fresh failures in evaluation/evidence/2026-12-05-donor-context. Continue with proposition-family coverage and evidence follow-ups across unrelated topics; fresh visitor still lost the plot on an empty-frame theory. Full audiovisual and independent human gates remain open.

2026-12-05: opt-in proposition/initiative pilot over the native runner. 404/404 clean default comparison rows and 60 unit tests passed; three short adaptive rehearsals logged, including actually timed unsolicited asides and real failures on comparisons and oblique topic repairs. Full film playback and independent twenty-minute human evaluation remain open. See evaluation/evidence/2026-12-05-propositions.

### 2026-12-06: integrated Dot handoff, ordinary declarations

Reproduced integrated baseline (174 tests, 2,395 zero-call turns, 235/240 adaptive repairs). Added two isolated, offline topic packets. Fixed diagnostic repair count 14 to 6; old adaptive cohorts unchanged at 235/240 repairs, no new packet routes. A live glass-engraver visit missed mixed statements and an indirect pivot. 180 tests, original control outputs unchanged. See [raw exchanges and reproduction](evaluation/evidence/2026-12-06-pach-ordinary/README.md). Keep this experimental; next test partial conversational uptake of compound declarations with clean context release.

### 2026-12-06: donor-inspired ordinary dialogue habits (Dot)

Published an opt-in offline habit route for compounds, hospitality, disclosures, repairs and previous-turn follow-ups. Local regression passed 192 tests; 2,395 earlier five-arm rows remained identical except elapsed time. New response-conditioned development cohort: 55/120 fully responsive vs 14/120; legacy cohorts: 15/240 vs 0/240. Assistant rated, not human or blind; eightfold and film/quality gates remain open. See [the experiment and transcripts](evaluation/evidence/2026-12-06-pach-habits/README.md). Next: follow visitor-provided observations and revisions across compound turns, then test with fresh visitors and never grade route coverage as relevance.

### 2026-12-06: evidence, period knowledge and independent character

Published opt-in observation, reference and combined individual routes on the Dot experimental line. The combined mode follows reported repeats and distinct named corrections, answers six source-backed subjects, can propose and drop a subject, and responds to entitlement differently from a genuine dispute or collaboration. Visitor turns may revise a reported observation, not core authored convictions. 228 tests and 2,395 unchanged legacy rows; no increase on the broad 55/120, so no general-quality or film-readiness claim. [Report, sources and scoring](evaluation/evidence/2026-12-06-pach-observations/README.md).

### 2026-12-06: thirteen film-grounded opinions for the antagonist

Added an opt-in mode linking original opinions and rebuttals to published scene IDs, with scoped follow-ups and boundaries inherited from the individual mode. Focus is on Pretorius's contradictory treatment of Henry as technically indispensable and free to question but not free to decline, and his distinction between making life and controlling its wishes. 241 local tests; 37/41 fully responsive on author-aware film probes vs 6/41 control, unchanged 55/120 broad cohort. No new audiovisual qualification. [Character review, sources and evidence](evaluation/evidence/2026-12-06-film-opinions/README.md).

### 2026-12-06: 500 original opinions

Added an opt-in offline repertory with twenty chapters of twenty-five distinct positions, scoped phrasing alternatives, topic-bound rebuttals and optional follow-through. All 500 verified through two public question forms; 251 tests. Targeted phrasing 32/48 fully responsive versus 1/48; broad 120 unchanged at 55/120. [Plan and results](evaluation/evidence/2026-12-06-opinions500/README.md).

2026-12-09 (isolated daily branch): tested matched experimental-control follow-through for sound and reflection. 25→10 repairs over 53 frozen targeted turns; six-turn improvised comparison 3→1 on the final matched replay, with the continuous-hum correction still missed. 272 tests passed and 360 historical control turns per arm were unchanged, zero model calls. Original rejoinders with source and abstention details in evaluation/evidence/2026-12-09-sensory-followthrough. No promotion or audiovisual/human qualification. Next: consume a corrective result without mistaking disagreement for a fresh topic or a new world fact.

2026-12-10 (isolated daily branch): accepted a visitor's explicit correction to the second-sound comparison without asserting any cause. 11→6 repairs over 63 fixed diagnostic turns, 3→2 on a seven-turn matched improvised visit; he still misses an alternate explanation and compound seat request. 274 tests passed, 360 broader controls unchanged, zero model calls. Audit found 274 of those 360 replies are the same three generic lines; prioritize a real donor/control comparison over rotating wording. See evaluation/evidence/2026-12-10-acoustic-correction.

2026-12-11 (isolated daily branch): executed the same 40 turns on the daily and main offline runtimes and aligned six archived donor configurations. Zero adjacent repeats in both Pretorius arms masked 40 and 39 generic repairs; all eight lost the postponed-walk referent. Added reproducible analysis and raw Pretorius traces under evaluation/evidence/2026-12-11-donor-replay. No donor installed or runtime promoted. A reference-resolution vs. response-inventory split is the next useful test, not more fallback wording.

- 2026-12-12: [Explicit-referent probe](evaluation/evidence/2026-12-12-referent-probe/README.md). Four known misses still failed when visitors stated the intended referent directly on main and the daily research branch. No runtime change.

- 2026-12-14: [Ordinary proposal experiment](evaluation/evidence/2026-12-14-ordinary-proposal/README.md). A scoped, period-grounded responder handles four fixed proposal phrasings; 360 historical replay turns unchanged, 276 tests passed. Improvised seven-turn visit did not improve: a natural vocative blocked the report and the explicit follow-up still failed. Opt-in only.

- 2026-12-28: [Evidence-request uptake](evaluation/evidence/2026-12-28-judgment-uptake/README.md). 60 recovered matched repairs, 585 tests and 12,040 exact historical traces; opt-in donor only.

- 2026-12-28: [Further-evidence detail](evaluation/evidence/2026-12-28-evidence-detail/README.md). 30 matched generic repairs replaced, 18 transfer repairs recovered, six inspection replies improved in adaptive visits; 589 tests passed. Subsequent reported findings still missed. Opt-in only.

- 2026-12-28: [Inspection follow-through](evaluation/evidence/2026-12-28-inspection-followup/README.md). 30 matched repairs replaced, 13 transfer repairs recovered, six adaptive findings handled; 593 tests and 14,351 earlier traces unchanged. Conditional opinion revision remains missing. Opt-in only.

## December 28 UTC: conditional reconsideration
Opt-in conditional revision connects inspection responses to evidence-dependent reconsideration or explicitly unresolved closure. See [qualification evidence](evaluation/evidence/2026-12-28-conditional-revision/README.md). 60 generic repairs replaced in 2004 matched turns, six adaptive visits improved, 596 tests and 15,383 preserved controls. No durable beliefs or production changed.

- 2026-12-28 UTC: bounded unresolved inquiry return, opt-in `hybrid-integrated-unresolved-return-offline`. See [execution and MINIMUS handoff](evaluation/evidence/2026-12-28-unresolved-return/README.md): 48 new contextual replies in 966 matched turns, 602 tests, 17,387 historical controls unchanged. No production promotion.

- 2026-12-28: Reopened reassessment candidate, 60 generic repairs replaced, 606 tests, 18,353 historical controls unchanged. See evaluation/evidence/2026-12-28-reopened-reassessment/README.md.

- 2026-12-28: Reopened acknowledgment candidate, 162 generic repairs replaced, 610 tests, 20,867 historical controls unchanged. See evaluation/evidence/2026-12-28-reopened-ack/README.md.

- 2026-12-28: Reassessment restatement candidate, 144 generic repairs replaced, 614 tests, 24,275/24,311 historical turns unchanged and 36 intended repeat repairs. See evaluation/evidence/2026-12-28-reassess-repeat/README.md.

- 2026-12-28: Source custody after provisional opinion, opt-in `hybrid-integrated-source-status-offline`, 216 generic repairs replaced, 618 tests, all 30,257 historical rows unchanged. See [evidence and MINIMUS interface](evaluation/evidence/2026-12-28-source-status/README.md).

- 2026-12-28: Evidence threshold candidate, opt-in `hybrid-integrated-evidence-threshold-offline`, 216 generic repairs replaced, 622 tests, 39,023 historical rows unchanged. Six untuned paraphrases still fail. See [evidence and MINIMUS transfer](evaluation/evidence/2026-12-28-evidence-threshold/README.md).

- 2026-12-28: Bounded evidence-question grammar, opt-in `hybrid-integrated-evidence-intent-offline`, 252 generic repairs replaced, 625 tests, all 48,305 historical rows unchanged. Post-implementation transfer 36/48 positives, zero false routes across 36 contrasts. See [evidence and MINIMUS handoff](evaluation/evidence/2026-12-28-evidence-intent/README.md).

## 2026-12-28 source-intent donor (opt-in)

A bounded question grammar distinguishes firsthand observation, established evidence and visitor testimony in the currently bound reassessment. The same selector validates the answer receipt for the existing evidence-threshold follow-up. No native state or production mode is modified. See evaluation/evidence/2026-12-28-source-intent/README.md for executed comparisons, collision and transfer limitations.

### 2026-12-28: correction/source precedence (isolated donor)

Opt-in `hybrid-integrated-source-correction-offline` preserves an immediately bound source question when an embedded "what I told you" clause erroneously activates correction uptake. The earlier mode remains the control. A full-turn testimony question, a correction with no reported correction payload or direct request, zero model calls and validated actor/source/assessment receipt are all required. The subsequent evidential threshold remains tied to that receipt; genuine corrections, intervening turns and unbound questions do not inherit it. Evidence under `evaluation/evidence/2026-12-28-source-correction/`. No native/production changes.

### 2026-12-28 08:10 CT: testimony revision donor
After a delivered assessment, source status or evidence threshold, an explicit
same-topic correction now replaces only the conversational testimony. Opt-in
`hybrid-integrated-report-revision-offline`, 108 positive tracks and 396 controls,
9,378 matched replies, 324 repaired moves, 635 unit tests. See
`evaluation/evidence/2026-12-28-report-revision/README.md`.
No native merger, verified facts, durable belief changes, or production mutation.

### 2026-12-28 09:10 CT: distinct competing testimony
Opt-in `hybrid-integrated-competing-reports-offline` binds a second attributed opposite finding to a delivered actor-local opinion assessment/source/threshold without treating it as a correction or verified fact. 5,616 matched turns, 252 targeted repair replacements, 639 tests and 76,585 prior exact turns. See [qualification and native Expression handoff](evaluation/evidence/2026-12-28-competing-reports/README.md). No native or production change.

### 2026-12-28 10:10 CT: report source dependence (experimental)
`pach_source_dependence.py` adds an actor-bound, one-use distinction between reported common/copy source, separate observations and unknown dependence after a competing-reports comparison. It cannot verify observations or modify cognition/world state. See [matched evidence](evaluation/evidence/2026-12-28-source-dependence/README.md): 432 targeted repairs, 8,964 matched turns, 642 full tests. Three unfamiliar adaptive paraphrases still fail. Native MINIMUS and production untouched.

- 2026-12-28: Observation vs interpretation donor, opt-in `hybrid-integrated-observation-dispute-offline`. 432 targeted matched repair replacements, 8532 unchanged, 8964 actual CLI replies equal; no model calls. Three fresh paraphrases still fail. See evaluation/evidence/2026-12-28-observation-dispute/README.md.

2026-12-28 12:10 CT: two-axis testimony, opt-in `pach_two_axis_testimony.TwoAxisTestimonyVisit`. Retains reported source independence and observation-versus-interpretation as separate claims in either adjacent order, tied to the exact returned comparison. 216 frozen visits/3,996 matched turns, 144 repairs replaced, 3,852 exact, 3,996 CLI replies equal; 650 tests and 100,831 unchanged prior traces. Six adaptive development pairs: three transfer, three unsupported paraphrases fail. [Evidence](evaluation/evidence/2026-12-28-two-axis-testimony/README.md). No native MINIMUS or independent voice qualification; preserve prior modes. Next test transfer to ordinary paraphrases with explicit exclusion and dialogue topic release.

### 2026-12-28 21:10 CT: ordinary reason requests
The existing 12 authored reasons have a new opt-in ordinary request entrance,
with exact prior-turn/acknowledgment custody and the original one-use guard.
120 reasons and 100 downstream challenge/criterion repairs recovered in
687 matched turns; 20 generic repair changes and 10 failed challenge tracks
remain explicit limitations. See [execution evidence and MINIMUS Expression
handoff](evaluation/evidence/2026-12-28-ordinary-reason/README.md). No new
opinions, world state, model calls, native deployment or main merge.

### 2026-12-28 22:10 CT: ordinary choice objection
An opt-in `CoercionChallengeVisit` recognizes an ordinary choice objection
only after an actually delivered actor-local coercion reason, then uses the
existing challenge and criterion. 30 targeted repairs in 92 matched turns,
62 exact rows, all CLI traces equal, 679 tests. Two genuinely new wordings
remain unsupported. See [evidence](evaluation/evidence/2026-12-28-coercion-challenge/README.md).
No native or production change; zero model calls.
Historical comparison: 138,747 compatible rows, exactly 20 intended changes
in the previous ordinary-reason fixture and 138,727 exact controls.

### 2026-12-28 23:10 CT: ordinary objection transfer
Opt-in topic-scoped assertion grammar reuses all six previous reason/challenge
pairs and delivered-reason custody. 24 repairs replaced in 276 matched rows;
252 unchanged, 682 tests, 138,839 exact prior controls. Six novel compositional
forms reached rejoinders; six less predictable phrasings failed. Broad reused
240-turn adaptive control is unchanged, 117 repair-pattern matches each arm.
See [evidence and MINIMUS donor seam](evaluation/evidence/2026-12-28-objection-transfer/README.md).
Next focus: ordinary social topic opening and decline/quiet company, not more
coercion phrase variants. No native or production change, zero model calls.

### 2026-12-29 quiet-company dialogue donor

Opt-in `hybrid-integrated-quiet-company-offline`: ordinary fatigue combined
with ambivalence about talking, and explicitly requested quiet company, can
receive a socially appropriate acknowledgement instead of a generic question.
A directly delivered quiet opening allows one same-actor decline before the
receipt expires. The parent still controls all substantive responses.
Matched CLI: 110 turns per arm, 28 repairs superseded, 78 identical complete
rows; all fourteen adverse controls unchanged. Four expiry-control repairs
rotated their generic wording, with no stale quiet receipt. Five of eight
fresh response-contingent opening visits succeed, three outside the grammar
still fail. Reused broad adaptive cohorts: 117 to 109 repair matches, with
two courtesy endings lost in the changed paths. This is an incremental
behavior change, not broad qualification. All 687 unit tests passed.
See [evidence and reusable donor interface](evaluation/evidence/2026-12-29-quiet-company/README.md).
All 139,115 compatible historical control rows are unchanged; one structured
referent probe is explicitly excluded. No production or native MINIMUS change.

### 2026-12-29 privacy closure

Opt-in `hybrid-integrated-privacy-closure-offline` respects a visitor's
distinct request for privacy after an actual quiet-company decline.
Bounded same-actor receipt, no substantive route override, no durable
facts or inferred physiology. Matched CLI: seven repairs replaced.
New response-contingent visits: 12 to 4 repairs. Reused broad adaptive
cohorts: 109 to 99 repair matches, zero model calls. A courtesy response
returns after each of five privacy replies; unrelated tea claims remain
unhandled. See [evidence](evaluation/evidence/2026-12-29-privacy-closure/README.md).
No promotion or native/production change.

690 tests passed; 139,225 compatible historical controls identical.

### 2026-12-29 sensory comparison

Opt-in `hybrid-integrated-sensory-comparison-offline`: source-bound
comparison of cup/taste, paper/ink and room/voice; distinguish visitor
preference, unmeasured impressions and causal evidence. One adjacent
receipt, no verified fact or physical action. Matched CLI 18 repairs
replaced; fresh response-contingent probes 8 to 2 repair routes; broad
adaptive cohorts 99 to 87 repair-pattern matches, 226/240 rows identical.
Two tea closures still fail. [Evidence and donor interface](evaluation/evidence/2026-12-29-sensory-comparison/README.md).
No promotion or production/native MINIMUS changes.

693 tests passed; 139,267 compatible historical controls unchanged.

### 2026-12-29 comparison questions and release

Opt-in `hybrid-integrated-comparison-conversation-offline` admits direct
questions into the existing sensory comparison lifecycle and respects
a visitor's adjacent request to end a completed comparison.
25 repairs replaced across 41 matched turns; fresh 16 to 4 repair
matches across 20 turns per arm. Reused broad adaptive 87 to 83 repairs,
228/240 normalized rows exact, zero inference. 696 tests passed; 139,296
historical compatible rows exact. [Evidence and MINIMUS donor interface](evaluation/evidence/2026-12-29-comparison-conversation/README.md).
Native MINIMUS and production untouched; no broad qualification.

### 2026-12-29 portrait judgment

Opt-in `hybrid-integrated-portrait-judgment-offline` separates a reported
sitter complaint from conjecture about flattery and appraisal of the
painting. Only adjacent delivered same-actor custody, no asserted sight
or motives. 27 repairs replaced across 50 matched turns, fresh 16 to 4
repair-pattern matches across 20 turns per arm. Reused broad adaptive
83 to 67 repairs, 220/240 normalized rows equal; zero inference.
699 full tests passed; 139,337 historical compatible rows exact.
[Evidence and donor interface](evaluation/evidence/2026-12-29-portrait-judgment/README.md).
No promotion or native MINIMUS/production change.

### 2026-12-29 literary judgment

Opt-in `hybrid-integrated-literary-judgment-offline` distinguishes
reported fictional conduct, reader appraisal and unknown authorial intent.
Scoped same-actor delivered receipt; no claim of having read the book.
33 repairs replaced across 69 matched turns; fresh 16 to 4 repairs
across 20 turns per arm. Reused broad adaptive 67 to 51/240 repairs,
224 exact normalized rows, zero inference. 702 tests passed and 139,387
historical compatible rows exact.
[Evidence and MINIMUS Expression donor interface](evaluation/evidence/2026-12-29-literary-judgment/README.md).
No promotion or native/production change.

### 2026-12-29 garden judgment

Opt-in `hybrid-integrated-garden-judgment-offline` distinguishes a
reported seasonal display, owner's pride, rationale, visitor preference
and closure. No observed-garden, soil diagnosis or action claim.
25 routes replaced across 45 matched turns; fresh 16 to 4 repairs
across 20 turns per arm. Broad adaptive 51 to 35/240 repairs,
224 exact normalized rows, zero inference. Full regression 705 tests,
139,456 historical compatible rows exact; final two wording adjustments
requalified through focused tests, adaptive replay and CLI.
[Evidence, donor recalibration and MINIMUS Expression interface](evaluation/evidence/2026-12-29-garden-judgment/README.md).
No promotion or native/production change.

2026-12-29 13:10 CT: isolated disclosure continuity after visitor intent correction and an appraisal. Nine new responses across 79 matched turns; generic repairs 42 to 33, two residual fallback wording changes. Five pre-frozen adaptive cards, repairs 10 to 6; third-person detail remains a miss. 240 earlier adaptive rows exact, 728 full tests and 139,793 earlier controls exact. Zero inference. [Evidence and donor interface](evaluation/evidence/2026-12-29-disclosure-continuity/README.md). Reviewed actual PARRY, AIML and ChatScript examples and period etiquette. No film playback, human qualification or native merge; next prioritize actual native port or broader subject-specific topic response over isolated narrow lines.

### 2026-12-29 2:10 PM CT: native Expression renderer donor
Actual MINIMUS certified reply C99 slice pinned at b386538d74534aa07a94f3913f622bd31c86724e. Versioned opt-in character wording preserves legacy digest and unchanged uncertainty, rejects wrong type/version and incompatible ACK, replays exact bytes after interruption and cold restart. 70 native executions, 61 byte-identical cold replay DBs, 24 prepare/ACK process boundary tests, 70 unrelated Henry records exact, 20 original MINIMUS query controls exact; UBSan 70 rows exact. Existing Pretorius 728 tests, 139,793 compatible historical controls unchanged. [Patch, source, raw results and concrete MINIMUS handoff](evaluation/evidence/2026-12-29-native-renderer/README.md). No native host/sink qualification or main changes, no human quality claim. Next integrate only with the existing authenticated owner lane and verify actual Tower delivery and self-hearing.

### 2026-12-29 3:10 PM CT: C99 opinion repertory donor
Ported existing 500 original opinions, 42 rejoinders and 21 bridges to zero-allocation immutable native lookup. All 3,521 typed/exact-direct comparison calls matched the existing authored reference, including misses, with identical UBSan output. Actual pinned MINIMUS native participant slice, opt-in policy: 500/500 prepared and separately ACKed topic-specific opinions versus 500 old uncertainty replies; 1,063 matched host rows, 1,061 byte-identical cold replays, unrelated actor preserved. Prior 70 native + 20 binding rows exact, 728 Python tests, 139,793 compatible historical controls. Modern lookup-only median 25.530 us Python vs 2.623 us C via ctypes. Compiled Pentium III-targeted relocatable object 107,032 bytes, not linked or run on target hardware. [Portable patch, build, raw evidence and adoption boundaries](evaluation/evidence/2026-12-29-native-opinions/README.md). No MINIMUS/main merge, real host delivery, semantic transfer or human quality qualification. Next connect the trusted native host policy, actual sink and authenticated prior-card continuation context.

### 2026-12-29 4:10 PM CT: trusted host binding and version custody
Retrieved current MINIMUS situated header b3f221c0d4ee621013e607397d34adaeb2732fdc at 1488d436b518ac0cbdfe6280af4c087ac972110d. Actual preparation now has a compile-time, owner-transaction-bound renderer activation option after exact candidate admission. Old reader demonstrably accepted the previous unfenced unknown opinion intention while leaving Rosa's question unresolved; corrected with lifecycle v2 and exact version/renderer validation. 51 actual C preparation/intention rows across baseline/off/on; 17 exact default pairs, three authored opinions reached (two distinct), ten rejected scope controls, 51 cold replay controls. Five cross-version scenarios reject 15 old-reader attempts and 25 deliberate metadata mutations; patched off build can safely finish v2. 14 original selection controls, prior native 3,521/1,063/70/20 and 728 full Python tests pass. [Patch, raw preguard failure, source and executable reproduction](evaluation/evidence/2026-12-29-native-host-binding/README.md). No full authenticated Tower sink, real participant delivery, native promotion or independent human acceptance. Continue same-actor prior-card custody and actual sink integration.

Current historical replay: 139,793 compatible turns, zero changed outputs, nine explicitly skipped incompatible cases.

### 2026-12-29: Native WHY custody (isolated research)
Qualified an opt-in C rejoinder on the pinned MINIMUS source seam, using actual dialogue lexer, source-bound C preparation and disposable SQLite. 54 matched C rows, 44 held-out refusals, 51 prior exact rows and 728 existing Python tests passed. Two valid same-actor WHY forms recovered; negative controls retain prior behavior. Synthetic signed receipt/self-hearing fixtures are not full live Tower or sink qualification. See [native WHY custody evidence](evaluation/evidence/2026-12-29-native-why-custody/README.md). Production and main unchanged; next exercise authenticated native Tower/sink end to end.
