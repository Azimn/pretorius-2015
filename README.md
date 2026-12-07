# Pretorius 2015

A small experimental conversational character inspired by the methods behind PARRY and ChatScript. The objective is believable conversation first, followed by autonomous growth through conversation. Not a general intelligence engine.

## Run the primary conversational development build

Python 3.10+, CPU-local, no external model, GPU or service required. From the repository root:

```sh
python chat.py --output visit.jsonl
```

Type `/quit` to leave. Choose a new output filename for each visit. The local JSONL transcript records the input, actual response, route and model-call count. The earlier mode `hybrid-integrated-opinions500-offline` is retained as a comparison control: the combined ordinary dialogue, habits, reported observations, period reference knowledge, character boundaries, 13 film-informed opinions and 500 original additional opinions. Historical donor research informs the rules; third-party dialogue banks are not installed. Conversation state is session-local unless the optional partner ledger is supplied. This is not the developmental learner's persistent SQLite state.

The consolidated default is `hybrid-integrated-conversation-recollection-offline`, which combines the earlier access, narrative, initiative, private-life, and versatile opinion layers. For a persistent host-selected visitor ledger and timed interaction, run `python chat.py --visitor guest --partner-state partners.json --idle-seconds 45 --output visit.jsonl`. Prior named modes remain selectable as research controls; the combined candidate now shares a single trust score. Run `python -m unittest -v test_conversation_access` for the public newcomer regression and transfer controls. The 12 quoted inputs are development examples, not the full 60-turn transcript. Unknown input remains classified as repair even when the Doctor offers a new subject. The expanded everyday and narrative packet banks add 120 families, 240 authored lines and 240 public language probes. The story packet is original fictional character texture, not a historical archive claim. `python -m unittest -v test_everyday_packets` compares 58 additional continuous development turns across four separate visits with the original unified mode. These are fixed development cases, not blinded adaptive conversation or human quality ratings. The Windows CI replay at d331b582 reported 38/42 baseline repairs versus 4/42 candidate repairs, with two failed language probes. The subsequent Ubuntu replay at aa6aa702 reported 55/58 baseline repairs versus 6/58 candidate repairs; two additional anecdote probes failed and were corrected in later commits. The shared errand-boundary correction affects both arms of the later replay. Both Windows and Linux passed all 358 tests at 011b962e. Ubuntu reported 55/58 baseline repairs versus 3/58 candidate repairs. The next expansion adds a 24-turn life-and-creation exchange and a 20-turn literature-to-science exchange, logging all runtime replies and longest nonrepair streaks (`python -m unittest -v test_extended_exchange`). It also makes explicit self-contained visitor statements accessible without stale context and permits deliberately authored topic transitions. At 7469addf, all 361 tests passed on Windows and Linux. The 102-turn fixed development comparison yielded 98 baseline repairs and one candidate repair (tea preference). The two longer visits completed 24 and 20 turns respectively without repair. At c973c324, all 366 tests passed on Windows and Linux, all four workflows succeeded, and all 102 fixed development turns completed without generic repair. Five initiative offers and ten follow-up replies were emitted in the adaptive authored probes. No independent conversational believability score is claimed.

To try the optional Doctor-initiated conversation mode: `python chat.py --mode hybrid-integrated-conversation-initiative-offline --output initiative.jsonl`. It adds 24 authored public observations, each with two context-bound continuations (72 authored utterances), after selected successful access replies. Offers are separated by at least three turns, expire on an unrelated reply, and do not supersede substantive existing routes. `python -m unittest -v test_initiative` exercises the actual spoken cue, expiry, boundaries, and an adaptive authored visitor policy. This specific mixin provides turn-level initiative; the live session adapter separately handles timed speech and silence.

The optional narrative mode (`python chat.py --mode hybrid-integrated-conversation-narrative-offline --output narrative.jsonl`) adds 14 bounded compositional visitor-story frames with two initial and two continuation lines each, or 56 authored utterances. It recognizes new combinations of people, places, objects and activities rather than requiring a separate exact sentence for each. It treats visitor accounts as unverified reports, not autobiography, world facts, or durable memories. `python -m unittest -v test_visitor_narrative` exercises 28 two-turn exchanges (56 turns per arm), alternate wording, scope expiry, negative controls, and preservation of the 102-turn development corpus in both initiative and narrative modes. These are authored development probes, not an independently recruited visitor evaluation. At e15f10d0, narrative qualification ran 371 tests with one failure: the past-tense 'came across' recognition defect. The narrative replay logged 54/56 nonrepair turns versus 0/56 in the initiative control, and preserved the earlier 102-turn corpus. The past-tense defect has been corrected in fdd02768; subsequent qualification remains pending.

The consolidated default mode (`python chat.py --mode hybrid-integrated-conversation-recollection-offline --output recollection.jsonl`) links recognized two-turn visitor anecdotes to existing public biography. Fifteen source-specific associations reuse already-authored public opening and detail text. It introduces no new biographical facts, does not earn trust, and excludes gated or blocked cards. It waits for the visitor's next statement, offers at most one recollection per four turns, and expires specific follow-ups on topic change. `python -m unittest -v test_recollection` exercises twelve three-turn pathways (36 turns), disclosure controls, non-repetition and prior corpus preservation. This is authored development evaluation, not independent evidence of conversational believability.

This is the principal experimental conversation build, **not a mature fidelity or conversational-quality qualification**. The published broad development result is 55/120 fully responsive turns; the new opinions improved targeted coverage but did not improve that broad result. No independent human rating or complete audiovisual verification is claimed. See [the source evidence and limits](evaluation/evidence/2026-12-06-opinions500/README.md).

For explicit control selection, run `python chat.py --help`; the previously named PACH modes remain available. The original persistent learning CLI, native reference, and historical checkpoints are retained separately as controls.

## Development workflow

`main` is the sole authoritative active development baseline. Begin each pass from its current verified head, not an old research branch. Use a short-lived integration branch only when needed to prepare a tested change; merge it back promptly and avoid parallel long-lived main copies. Never rewrite history or replace the canonical runtime with an old launcher. Historical controls and conflicting branch snapshots are retained in the Git history and `research/branch_archive/`; they are not extra active runtime engines. See [the consolidation audit](evaluation/MAIN_RECONCILIATION_2026-12-07.md). The next conversational quality priority is unseen-phrase generalization, not inventory growth.

## Run the original developmental learner (control)

Python 3.10+; no packages, GPU, network or LLM required for the character.

```sh
python pretorius.py --db septimus.sqlite3
python -m unittest -v
```

Try "What is zelpharium?", followed by "It is a fictional mineral.", then restart the program and ask "Have you heard of zelpharium?" The system stores a sourced fact and creates a new entity-specific conversational rule. /stats reports database counts; /recall zelpharium shows the matching recorded turns. The frozen control uses a separate fresh database with --frozen.

The initial repertoire contains 20 authored pattern families with response alternatives, unknown-topic questions and nonrepeating fallback choices. New rules are deliberately narrow and can generalize across five question forms. This is a small proof of mechanism, not a reproduction of Rose's linguistic coverage. No arbitrary grammar induction or autonomous belief correction is claimed.

## Historical development

```sh
python replay.py --db smoke.sqlite3 --limit 450
```

This exposes the system to source observations in chronological order and verifies replay mechanics. It is not a meaningful training run or generated dialogue. For interactive simulated historical conversations, optionally run a local Ollama model:

```sh
python replay.py --db childhood.sqlite3 --model qwen3:14b --limit 10 --turns 12
python pretorius.py --db childhood.sqlite3
```

Repeat replay to resume at the next incomplete event. The teacher can speak only as another participant; it does not produce Pretorius's replies, write his database or receive the expected belief changes. Each exchange persists as it occurs. Use separate databases for source-observation smoke tests, active learning, and frozen controls. The JSONL stdin/stdout protocol supports a separate external conversational teacher: send {"text":"What is zelpharium?","speaker":"Anna","event_id":"E01","origin":"simulated_dialogue"} and read one JSON reply per line. The optional Ollama path is not tested by the offline suite.

## Source archive

The unchanged source records are from [Septimus Web Sim, pinned revision](https://github.com/Azimn/Septimus---Web-Sim/blob/2e2ffb0658dea77da4b6cece1b783ad236bf30ff/canon/Pretorius_v12_450_Events_Complete.jsonl), source blob 718dcc2d5ba4feccdef1690d447edfcebaa9bfb5. This is a reconstructed fictional autobiography, not a transcript of actual runtime experiences. The first detailed event is September 1859 and the last June 1899. Childhood before 1859 is not included. Source events remain distinct from new simulated dialogue. The teacher is given scene observations, not expected belief or relationship changes. A future event's data is not preloaded into the character.

## Evaluation and limits

The original [PACH shared-state pilot](evaluation/evidence/2026-12-05-pach-pilot/README.md) compares select authored behaviors, visitor-scoped recall and local generation. It remains an explicit research control, not a conversational qualification.

The first milestone is offline acquisition of a new rule, persistent recall, graceful uncertainty, source tracking, a no-learning control and an interrupted replay recovery test. A 450-event source replay is a plumbing test only. Human conversational quality, unconstrained rule induction, richer syntax, emotional development, actual historical fidelity, and sustained teacher-driven development are not established. The simple definition extractor can misunderstand language and is deliberately conservative. This initial Python implementation is a rapid independent reference, not a C99 port or ChatScript engine. Keep the learning and conversation tests independent from existing cognitive architectures.

## Full lifetime curriculum

Run all 450 historical scenes, with the local model dynamically playing the other participants. The doctor generates every reply and writes his own acquired rules. Use a new folder for each experimental condition.

```powershell
python lifetime.py --model qwen3:14b --output lived-1899 --turns 24 --minimum 8
python pretorius.py --db lived-1899/life.sqlite3
```

The model must already be running in Ollama. Training resumes on the next incomplete event, and saves a SQLite snapshot every 25 completed events. The two scenes with no other participant are labeled simulated observations. At 8 to 24 exchanges per scene, a full adaptive run would involve 3,600 to 10,800 exchanges (subject to interruption). This is the recorded life from age 17, not a complete childhood or the subsequent Tower simulation.

For a reproducible, offline source-grounded baseline, run `python lifetime.py --output archive-control`. That mode is an intentionally mechanical six-turn exchange per source event, not an LLM-generated simulation. Use `--frozen` with a different output directory to compare learning disabled. GitHub Actions executes both full control runs, compares actual growth, and publishes the state databases, dialogue transcripts, rule records and checkpoint files as an artifact. No external model credentials are required for this control.

The runtime acquires cue-linked reports through ordinary utterances such as "About the blue ledger: Anna found a missing page." It creates a new persisted cue-specific recall rule, preserves speaker, source turn and event provenance, and supports questions such as "What do you recall about the blue ledger?" The reported claim is not verified fact or an authored autobiographical memory. An acquired rule is a limited pattern/response family, not a learned grammatical construction. The teacher cannot directly edit the learner. The adaptive model path still requires separate qualification. Do not confuse the scripted archive-control artifact with the resulting adaptive individual.

## Developmental language plasticity (v0.3)

The [ethical boundary](ETHICS.md) is deliberate: no generated childhood before September 1859, and no deliberately abusive developmental treatment. Existing source material is unchanged. The narrow runtime guard is not a substitute for review of generated scenes.

The new language learner acquires lexical aliases, partner-specific preferences, and a restricted productive question construction from two different capability examples. For example, after hearing "A sieve can separate flour" and "A filter can separate sediment," it can use the learned verb slot in "What can a centrifuge separate?", admit ignorance about the new entity, and acquire a new example from "It can separate liquids." It does not assume that the third entity can do anything until told. This is bounded construction induction, not general syntax acquisition or ChatScript compatibility. All records retain turn provenance and persist offline. The frozen control prevents acquisition.

The earlier lifetime artifact is retained as a baseline. Run new training in a new directory to keep versions distinct. The tests include unseen-subject transfer, restart, no-learning ablation, cross-partner context isolation, alias recall, and the ethical replay boundary.

## Authored historical dialogue pilot

`python historical_pilot.py --output historical-pilot` runs the first five encounters, with newly authored teacher-side speech grounded in the corresponding archive records. The archive itself is not edited; the pilot adds plausible dialogue and ordinary language-learning examples, not canonical quotations. The learner alone supplies all replies. A matching frozen run uses `--frozen` and a separate output directory. CI publishes actual transcripts and databases, including a checkpoint for each scene. This pilot tests transfer across encounters, not a full interactive lifetime or demonstrated believability. Neither the historical characters' predicted emotional reactions nor their expected belief changes are written to the learner.

## v0.4: Ordinary speech and historical expansion

The authored pilot now spans twenty recorded events from September 1859 to March 1862. Run `python historical_pilot.py --output pilot-v04` with a fresh output directory; use `--limit 5` to repeat the original five-event curriculum. New utterances are authored reconstructions, not original historical dialogue. The same archive and humane developmental boundary apply.

The discourse layer learns sourced first-person action reports and induces a reusable action-question frame only after two distinct speakers report different objects for the same verb. It also handles a bounded set of ordinary speech acts, partner-scoped contextual follow-ups and topic retrieval using overlapping meaningful words. The closed seed verb lexicon, grammar and response strategies are still authored; this is not full language induction, a ChatScript port, or demonstrated general semantic understanding. Separate active/frozen runs and actual transcripts remain available in GitHub Actions. The 20-event pilot is not the full adaptive lifetime.

## v0.5: Developmental register and mature voice stability

Stylistic plasticity is distinct from knowledge acquisition. The character may learn new facts, words, conversational constructions and preferences throughout life, but speech habits may only be induced during active simulated historical encounters from September 1859 through June 1899. A reviewed neutral opening must be heard in compatible question contexts across at least two independent scenes and two distinct question bodies during the formative period (1859-1867), or four during adulthood (1868-1899). The thresholds are engineering choices, not human developmental age calibrations. Repeated ordinary modern chat cannot change these acquired habits. The full adaptive historical run automatically seals the style state at completion; `python pretorius.py --db PATH --seal-style` explicitly seals an existing state without disabling other learning. There is no automatic unseal.

The initial mechanism learns a bounded discourse-opening inventory (e.g. "Pray,"), not arbitrary slang or whole-person style transfer. Actual habits are initially empty, require exposure evidence and are reused sparsely in compatible questions, never by echoing the current teacher line. Original incoming utterances, actual replies, exposures and uses remain auditable. The static five-form lexicon is reviewed and constrained; it is not open-ended phrase discovery. No claim of human developmental equivalence or film-quality voice is made.

The alternate twenty-event style curriculum (`python historical_pilot.py --style-curriculum --output style-pilot`) adds different recurring expressions for the historical participants while retaining the original authored curriculum for comparison. It is authored fictional dialogue, not a transcription, and not a complete model of historical speech. CI tests transfer into the Doctor's own replies and locks the learned inventory before an ordinary modern-chat exposure challenge.

## Mature character fidelity

See [FIDELITY.md](FIDELITY.md) for the distinction between film canon, reconstructed developmental history and a mature character evaluation. The non-training interview tool collects original prompts and actual runtime replies without changing the source state. Public development cases are not an independent held-out assessment.

## v0.6: selective plasticity and a longer developmental pilot

Run `python historical_pilot.py --extended --limit 35 --output extended-v06` in a new directory. The alternate authored curriculum spans September 1859 through June 1863. The original archive is unchanged. All added speech is fictional reconstruction; no new childhood scenes, intentional abuse, or forced emotional outcomes are included.

The temperament module separates tentative sourced definitions (two distinct contradictory reporters other than the original source) from two authored dispositional domains: experimental record keeping (two distinct favorable outcome reports) and career ambition (six distinct favorable outcome reports). Mere repeated recommendations do not revise these dispositions. All threshold values and initial career preference are provisional engineering choices. The record-keeping stance begins undecided. Reports are not independently verified observations; distinct speakers are only a proxy for corroboration. The supplied counterfactual test uses invented outcome reports in an isolated copy, not historical experience. No DCC or canonical fidelity score is claimed. The existing mature register seal remains in place; this is not a general personality learning system or ChatScript port.

## v0.7: Native ChatScript expressive layer

The optional native layer uses the actual upstream ChatScript 14.1 engine pinned in `native/UPSTREAM.json`. Its original Pretorius-specific topic scripts use concepts, canonical word matching, topic selection, rejoinders (including nested rejoinders), gambits and recurring expressions. These are authored rules, not learned language. Harry is the upstream public demonstration bot, not Rose or a Loebner-winning personality.

On Linux, obtain the pinned upstream checkout, copy `native/PRETORIUS` into its `RAWDATA/PRETORIUS` and `native/filesPretorius.txt` into `RAWDATA`. From the ChatScript root run `BINARIES/LinuxChatScript64 local build1=filesPretorius.txt`, then `BINARIES/LinuxChatScript64 port=1025` on a trusted local machine with the port protected from external clients. From this repository run `python pretorius.py --db PATH --native-port 1025`. The optional bridge uses localhost only and rejects native command inputs. Do not expose the ChatScript server to untrusted networks.

The Python runtime retains its acquired memories, beliefs, dispositions and provenance. For eligible non-learning replies, it may choose the native expressive response; it records the actual output and a native-prefixed rule ID. Native topic context is reset when the learner supplies a response instead, preventing unseen native replies from controlling later rejoinders. The existing offline reference remains the default. CI compares Harry, the Python reference, native Pretorius and the integrated version with identical prompts. Results are exploratory transcripts, not fidelity scores. Full historical adaptive training with the native layer is not yet implemented.

### Meaning-sensitive narrative reactions

At aff4f4bf, all 377 tests passed on Windows and Linux. All four workflows succeeded. The corrected narrative replay produced 56/56 nonrepair turns and all twelve three-turn public recollection pathways passed. These are authored development probes, not an independent conversational-quality score.

The subsequent meaning-sensitive narrative layer distinguishes 26 explicit reaction subtypes across learning, accomplishment, disagreements, letters, reading, and decisions. Each has two authored response alternatives (52 utterances). It selects meaning-specific speech before the generic narrative continuation and logs the subtype without inventing visitor facts. `python -m unittest -v test_narrative_reactions` checks contrastive wording, distinct live replies, negation and context expiry, and whether an associated recollection preserves the visitor's expressed meaning. Qualification pending.
