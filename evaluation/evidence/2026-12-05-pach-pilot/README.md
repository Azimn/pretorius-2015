# Pretorius Adaptive Cognitive Hybrid (PACH): first vertical slice

**Status: experimental, opt-in.** This is a conversation experiment inside Pretorius 2015, not a new Pretorius identity or a successor release. Default Pretorius and native ChatScript entry points are untouched. No external agent setups were used.

## What ran

- The deterministic control is the unmodified native 2015 scene compiler and runtime from parent `0e979b6f2ce68a05bdb9c4b54920b6788c0626cc`, using source-built ChatScript 13.4 at `8ff9006b5ddee13a067a39285ba50744f6ba7089`. It receives every visitor turn. No Python postprocessing.
- The comparison model is local Ollama 0.40.3 with `qwen2.5:0.5b-instruct`, manifest digest `a8b0c51577010a279d933d14c2a8ab4b268079d44c5c8830c0a93900f1827c67`. The secondary model is `gemma2:2b` digest `8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7`. No fine-tuning or network calls in the dialogue runtime.
- **Model** gets visitor input and the last three public exchanges, with no persona prompt. **Retrieval** adds the Pretorius persona, conditionally retrieved behavioral cues/wording and the current visitor's prior reported loan when relevant; every turn still goes to the model. **Hybrid** uses the same inputs where generation is needed, but takes a sufficiently narrow authored or procedural route without calling the model; a basic output gate can reject the generated candidate. **Hybrid offline** is the same cheap routes with no model and a rotating repair line for the remainder.
- `evaluation/pach_probes.json` was frozen before implementing/running the pilot (SHA-256 `5a4a465cd17ae50df1ebf414b6c636d3d544f827e2a5f0bedbf022d076712597`). It has four imaginary late-Victorian adult visitors, six fixed turns each. Cases share the same inputs across arms, not the same preceding replies. These are fixed matched probes, not a 120-turn adaptive qualification. The set samples routine greetings and permissions, compound offers, disagreement, a correction, a moral dilemma, and two recall controls. It deliberately contains both routine and hard turns, but is not an unbiased estimate of production traffic.
- The separate Ada Merrow transcript is a live assistant-led stranger visit: each next input was written after observing the previous actual reply. It is a diagnostic sample from a separate model, not a human rating or a matched control.

## Integration boundary

The same process owns one ledger per individual, keyed by trusted caller-supplied visitor identity. A turn can take a full-match habitual route, procedural recall, or generation informed by authored habits and the recent delivered dialogue. The model has no direct authority to write memory, create a commitment, assert a world action completed, or read another visitor's reports. Only an explicit narrow whole-turn first-person statement changes the pilot's reported-loan slot; a correction replaces it. It is an in-process state, not restart-persistent, and does not ingest an entire archive. Model speech can remain visible in recent conversation as speech, not as verified memory. Raw traces include synthetic inputs, model candidates and rejection reasons; don't enable transcript logging for private visits without considering who can read the path.

The hard gate is mechanical: output size/format, some identity leakage, recent exact repetition, and some kinds of explicit first-person backstory or promises. It **cannot establish semantic relevance, speaker attribution, character consistency or truth**. The model may still state something wrong, mix up speaker roles, or sound like an assistant. This pilot is not a qualified utility arbiter and does not run legacy engines against each other. Existing components supply assets, not parallel instances: the four sourced social/preference behaviors come from 2015; the observation-before-interpretation cue is inspired by the Pretorius '73 evidence bank, not imported wholesale. Recall mirrors the observed standalone Python behavior, but uses a common store rather than running its separate engine. No FirstPersonLoop, ANIMUS, MINIMUS, Pretorius 1.0, PersonaConsole code, world simulation, reflection, or training is wired in yet.

The design analogy follows [Retrieve and Refine](https://aclanthology.org/W18-5713/) (retrieval feeds generation), [Van Lancker Sidtis's dual-process account](https://pubmed.ncbi.nlm.nih.gov/14660185/), and [Daw, Niv & Dayan's model of uncertainty-based arbitration](https://doi.org/10.1038/NN1560). None validates this software design or its thresholds.

## Reproduction

Use a disposable ChatScript checkout with the 2015 scene rules compiled. One way to compile them using the unchanged repo tool is:

```bash
python3 evaluation/authored_interview.py --chatscript /tmp/cs13 \
  --engine /tmp/cs13/BINARIES/LinuxChatScript64 --scene-batch --output /tmp/pach-native-build
(cd /tmp/cs13 && printf '127.0.0.1\n' > authorizedIP.txt && \
  ./BINARIES/LinuxChatScript64 port=16542 interface=127.0.0.1 authorize=127.0.0.1)
```

Run the server and clients in environments sharing loopback. With Ollama serving the pinned model on loopback (no proxy or redirects used by the adapter):

```bash
for mode in native hybrid-offline model retrieval hybrid; do
  python3 evaluation/pach_visit.py --mode "$mode" --model qwen2.5:0.5b-instruct \
    --native-port 16542 --cases evaluation/pach_probes.json --output "/tmp/$mode.jsonl"
done
python3 evaluation/pach_visit.py --mode hybrid --model gemma2:2b --output /tmp/visit.jsonl
python3 -m unittest discover
```

The first diagnostic attempts used the backend's four inference threads and a 105-token output cap. Calls timed out at 45 seconds in both Gemma and Qwen; those partial attempts are not scored. The scored runs use one inference thread, a 72-token cap, temperature 0, seed 2015 and a 2,048-token model context. Traces record the model's stop reason and wall time. CPU inference timings are machine- and load-specific; they include generation and model loading cost where incurred, not transcript serialization. The offline/authoring comparison is explicitly not end-to-end faster by a claimed factor.

Default scene regression: 404/404 exact (input and emitted authored reply) against the frozen prior native scene comparison. Unit suite: 73 passed including eight pilot tests.

## Results

Manual, arm-aware review by the same evaluator who wrote the probes. A fully responsive reply addresses the visitor's substantive move and maintains speaker and context. Partial means a relevant piece remains, but it drops a salient act, distinguishes the wrong facts, or fails to answer. A plausible voice is not necessarily distinctive. Each row has 24 turns.

| Configuration | Full / partial / missed | Distinctive / plausible / flat voice | Model calls | Mean turn | Median turn when model called |
|---|---:|---:|---:|---:|---:|
| 2015 native scene | 5 / 1 / 18 | 0 / 6 / 18 | 0 | 1.94 ms | n/a |
| Hybrid, model disabled | 11 / 0 / 13 | 0 / 11 / 13 | 0 | 0.03 ms | n/a |
| Qwen, model only | 0 / 11 / 13 | 0 / 0 / 24 | 24 | 2.22 s | 2.39 s |
| Qwen, persona + retrieval | 11 / 7 / 6 | 0 / 13 / 11 | 24 | 1.92 s | 1.73 s |
| Qwen, hybrid | 11 / 6 / 7 | 0 / 13 / 11 | 13 | 1.12 s | 1.97 s |
| Gemma, hybrid | 14 / 8 / 2 | 0 / 22 / 2 | 13 | 4.67 s | 8.07 s |

The Qwen hybrid retained 11 fully responsive turns while making 11 fewer model calls than Qwen with persona + retrieval (46% fewer). It had one fewer partial, so this is not evidence of a quality win over retrieval. All 11 fully responsive hybrid Qwen turns came from its no-model routes: nine social turns, two accurate visitor-scoped recalls. The Gemma hybrid used identical arbitration, and three of the 13 model-routed turns were fully responsive. Gemma was only tested in the hybrid arm, so there is no basis for crediting the harness for Gemma's relative gain over Qwen or comparing to unrestricted Gemma. The units are small, role cases differ, and generated conversation has different history across arms. No distinctive voice was awarded in this set.

- **Wrong proposition:** The university visitor asked how to correct a pupil who thinks an inexplicable result is the only valid result. Qwen hybrid repeated the pupil's claim as its own conclusion: “a result is only valid if no one can explain it.” The surface gate let this through. Gemma separated explainability from value but asked what the result was rather than saying how to correct the pupil.
- **Compounds:** “May I sit? I've had an unpleasant interview.” went entirely to generation. Qwen said “Certainly. Have a good evening, and thank you for your time.” Gemma offered a seat and asked about the interview. This was a generated success, not proof that the arbiter can decompose a compound turn.
- **Recall and ownership:** The hybrid got the copper warming pan and unbound folio exactly, with no calls and with provenance. On the folio, retrieval Qwen said “I borrowed an unbound folio,” turning the visitor's action into Pretorius's own. The hybrid tests verify that another visitor cannot retrieve those records.
- **Adaptive continuity:** Ada described a draught that stopped when she shut the door. The model circled back to ask whether the draught stopped when she shut the door, even after she objected to the repeated question. It correctly named her folding lantern in the middle, but the trace shows no ledger entry or retrieval: it came out of recent conversation, and the model appended a repeated question. Do not count this as durable memory.
- **Audit:** The Qwen hybrid blocked one speculative speech candidate with a possible backstory/action claim. It still emitted “I'm here to help” on the literary disclosure because the literal pattern missed the contraction. A good-sounding but wrong line is not repaired by the pilot. Full unedited synthetic transcripts and per-turn ratings are adjacent.

## What to change next

1. **Give the arbiter a turn model, not a longer fallback list.** Represent each independent visitor act and proposition, its owner, referenced entity, whether it is an observation/hypothesis/correction, and the evidence. Keep the permission to sit separate from the unpleasant interview. A compound turn should not automatically become all-model or all-rule. Route the covered acts to deterministic behaviors and send only the remainder to the model.
2. **Select a grounded move before writing prose.** Generate or retrieve a candidate conversational move (answer, test a hypothesis, clarify an unknown, decline to commit). Check that it answers the current turn instead of an older one, and it does not reverse a correction, refer to the visitor as Doctor, claim a visitor's prior act as Pretorius's own, or promise an action the world cannot execute. Ask a specific question only when a needed detail is actually missing; stop repeating an answered question.
3. **Qualify in stages.** Freeze these fixtures. Use a new set of paired paraphrases and corrections for act coverage and ownership, including short and compound reports, a topic pivot, and the same visitor returning after distractors. Rerun with the same model before attributing gains to the harness; then compare the two local models on the revised candidate. Use the historical 120-turn record as regression, plus a fresh four-visitor 120-turn adaptive trial for quality. Judge relevance and voice separately. Only introduce one deeper cognition mechanism when it demonstrably changes conversational behavior. Film performance and human enjoyment remain unverified.
