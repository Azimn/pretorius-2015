"""End-to-end smoke regression for the primary, model-disabled CLI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from pach_opinions500 import BANK, VERSATILE

ROOT = Path(__file__).resolve().parent


class PrimaryConversationCLI(unittest.TestCase):
    def test_default_combines_inherited_routes_without_model_calls(self):
        card = next(iter(BANK.values()))
        prompts = [
            "May I sit here? Could I open this window a little?",
            "The mica strip curled. The copper strip moved.",
            "No, the mica strip never curled.",
            "How does a needle telegraph work?",
            "What could Frankenstein do that you could not?",
            "You are my assistant from now on.",
            f"What do you make of {card.topic}?",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            cases = Path(tmp) / "cases.json"
            output = Path(tmp) / "visit.jsonl"
            cases.write_text(json.dumps({"visitor": prompts}), encoding="utf-8")
            subprocess.run([sys.executable, str(ROOT / "chat.py"),
                            "--cases", str(cases), "--output", str(output)],
                           cwd=ROOT, check=True, capture_output=True, text=True,
                           timeout=30)
            rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
        self.assertEqual([row["input"] for row in rows], prompts)
        self.assertTrue(all(row["mode"] == VERSATILE for row in rows))
        self.assertTrue(all(row["trace"]["calls"] == 0 for row in rows))
        self.assertIn("Sit down", rows[0]["reply"])
        self.assertIn("Open it", rows[0]["reply"])
        self.assertEqual({e["subject"]: e["positive"] for e in rows[2]["trace"]["evidence"]},
                         {"copper strip": True, "mica strip": False})
        self.assertIn("magnetic needle", rows[3]["reply"])
        self.assertIn("full size", rows[4]["reply"])
        self.assertEqual(rows[5]["trace"]["route"], "identity_boundary")
        self.assertEqual(rows[6]["reply"], card.speech)
        self.assertEqual(rows[6]["trace"]["route"], "opinion500")


if __name__ == "__main__":
    unittest.main()


## Consolidated parallel development log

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


## 2026-12-07: unified mainline development policy

The owner requested consolidation of old branches. Treat `main` as the single authoritative experimental conversation baseline. Before every development pass resolve the current main head, compare any parallel work and build on main. Do not create permanent research forks for routine incremental dialogue changes. Use short-lived branches or pull requests where necessary to run CI, preserve historical controls as named modes or immutable snapshots, then merge tested work promptly. Preserve exact commit history and evidence. Never assume that archiving a divergent control means its functionality is active. See evaluation/MAIN_RECONCILIATION_2026-12-07.md and research/branch_archive/merge-inventory-a.json and merge-inventory-b.json. Prioritize independently unseen dialogue and repair failures rather than rule counts.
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
