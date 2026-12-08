# Primary research foundation: Alexa Prize SocialBot (2017–2021)

Owner direction, 2026-12-08: recover and execute existing implementations before inventing replacements. Conversational quality is the gate, not rule inventory or cognitive complexity. The runtime remains offline and non-LLM. External engines are research comparators until they beat the existing implementation on relevant tests and pass licensing, identity, privacy, and resource checks.

Primary proceedings: https://www.amazon.science/alexa-prize/proceedings. The 2017–2021 challenge reports are the organizing research collection, alongside PARRY, ChatScript, AIML and Rosie as historical comparators.

| System / paper | Mechanism to recover | Source / execution status |
|---|---|---|
| Emora STDM (Finch and Choi, 2020) | NATEX, dialogue graph, information-state rules | https://aclanthology.org/2020.sigdial-1.32/ ; https://github.com/emora-chat/emora_stdm at d0a81489e381af5f49fd128a1fadb8ac835f5e6f. Source inspected: README, NATEX tutorial, setup.py, real DialogueFlow and tests. Setup metadata says MIT but repository root lacks a standalone license; verify rights before redistribution. |
| Chirpy Cardinal | competing response generators, ranking, prompt handoff | https://github.com/stanfordnlp/chirpycardinal at a43f0cf3cc21c406a4acd60428d53c44c15f5947. AGPL-3.0; source inspected. Full bot requires services and model infrastructure; isolated actual ranking code probe first. |
| WiseMacaw (2017) | reusable activity flow and release/hold | https://github.com/dk000000000/WiseMacawAI at cd9fb1e332bd9619f00613ee160a5c23b11aca09. Custom Timeleap Punisher license, not assumed compatible. Flow controller depends on numpy; full bot uses Alexa, Redis, and other services. No code redistributed. |
| Sounding Board (Fang et al., 2018) | hierarchical miniskills, engagement, content graph | https://aclanthology.org/N18-5020/ ; https://sounding-board.github.io/ . Paper/project found; runnable source not yet recovered. |
| SlugBot (Bowden et al., 2019) | expansion, comparison, contingency, temporal discourse | https://arxiv.org/abs/1907.10658 . Paper found; runnable source not yet recovered. |
| Athena 2.0 (Juraska et al., 2021) | contextualized discourse constraints, generator ranking | https://aclanthology.org/2021.emnlp-demo.15/ . Paper found; runnable source not yet recovered. |
| Alquist (2018) | reusable sub-dialogues | https://www.amazon.science/alexa-prize/proceedings/alexa-prize-socialbot-based-on-sub-dialogue-models . Paper found; runnable source not yet recovered. |

## Executable recovery

The isolated workflow checks out the exact upstream commits. It runs actual Emora NATEX patterns and stateful DialogueFlow, and upstream tests; actual Chirpy ranking class definitions over synthetic response objects, with service imports excluded; actual WiseMacaw flowControler methods. It captures per-engine JSON and upstream test XML. These are component probes, not full bot executions or human conversations. Checkout credentials are not persisted and no secrets or API keys are required. No upstream source or dialog corpus is vendored. Dependency failures must be recorded, never reported as successful execution.

The local development environment cannot resolve github.com or PyPI, so direct clone/pip failed. Native source was recovered from exact GitHub Actions artifact 16179913899 (main 7440e027109ac6dd901f61c6dcf6577f77bec748). Baseline 513/513 local unittest tests passed. The candidate added three tests and all 516 passed locally with competition enabled; the final default was returned to legacy, and targeted tests passed again. CI must verify final exact commit. The paired run of existing 11 exploratory visits (84 turns) yielded 56 repairs in each build, zero competing candidates, zero changed replies. This is negative evidence: repair-only candidate selection does not yet improve coverage. The experimental switch defaults off. It is intentionally not called a production replacement. It does demonstrate that one rejected repeated candidate need not suppress another valid one; currently verified by controlled tests.

Run locally without external dependencies: python -m unittest discover -q; python evaluation/alexa_prize/paired.py alexa-native.json. Run external component probes through the Alexa Prize upstream recovery workflow. The Emora diagnostic compares native donor recognition against upstream NATEX on 24 labeled utterances, including negatives, and separately runs a two-turn graph. Both pattern sets are development examples; no claim of held-out generalization. The original 100-visitor corpus is not bundled here; use evaluation/replay_visitor100.py with the original archive when available. That replay and fresh adaptive 20-minute interviews remain required before promotion.

## Promotion gate

First require reproducible source, license and actual execution; then paired semantic/intent accuracy (including false positives and abstention); then frozen regression and independent fresh interactive conversations, with blinded judgments where possible of relevance, continuity, initiative, depth, voice and naturalness. Treat repair counts as diagnostic only. Do not force the Doctor into an assistant or mutate his beliefs to improve engagement. Reject unused or inferior mechanisms rather than preserve them because we built them.

## First measured result

See [first upstream execution](FIRST_EXECUTION.md) for the actual CI results and the fixture-path correction. All three component probes executed; Emora's initial accuracy tied the native comparator. Production replacement is not warranted by the initial diagnostic.
