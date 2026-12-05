# Pretorius 2015

A small experimental conversational character inspired by the methods behind PARRY and ChatScript. The objective is believable conversation first, followed by autonomous growth through conversation. Not a general intelligence engine.

## Run immediately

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

The first milestone is offline acquisition of a new rule, persistent recall, graceful uncertainty, source tracking, a no-learning control and an interrupted replay recovery test. A 450-event source replay is a plumbing test only. Human conversational quality, unconstrained rule induction, richer syntax, emotional development, actual historical fidelity, and sustained teacher-driven development are not established. The simple definition extractor can misunderstand language and is deliberately conservative. This initial Python implementation is a rapid independent reference, not a C99 port or ChatScript engine. Keep the learning and conversation tests independent from existing cognitive architectures.
