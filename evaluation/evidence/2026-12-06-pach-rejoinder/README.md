# Pretorius: an ordinary favor and a questionable observation

## What we tested

A visitor asks for a hand with a heavy box and at the same time reports a surprise involving a glass slide. One visit supplies a second direct observation; one retracts the first observation after discovering a label mix-up; one explicitly closes the topic and later invites a different subject. No visitor uses the words “scientist,” “villain,” “cruel” or “morality.” The cases are matched and fixed; the first two share turns 1 and 2 and the closure condition also shares that prefix. Do not count repeated prefixes as independent evidence.

`heldout.json` was frozen before running the comparators and then used for development, so only the comparator runs are held out from this cycle's tuning. SHA-256 `f0f4cc82a4fd84a399dc1a55f0bf12100b4933c2f24b80d355922304dbed2d2b`. `transfer.json` was frozen before candidate implementation, uses a pointer and a sore visitor instead of the glass and labels, and includes quoted and refused requests; it is a small transfer diagnostic (SHA-256 `2293e5a768097ef51326c11b82d06aafd09a41a60888b604bd5e05d1cd852746`), not an independent acceptance set. No claim of blind ratings or human testing.

| Comparator | Exact source | Mode |
|---|---|---|
| Native / original PACH | `d21e3be4c97f17ec97d4c91b908eb2eb91f9061a` | Native ChatScript 13.4 `8ff9006b5ddee13a067a39285ba50744f6ba7089`; PACH with model off and with Qwen |
| Scientist-first | `33323fdc03fa960fcac81c5c3d11daacbf17a66d` | `hybrid-scientist-voice`, Qwen; existing 32 directly cued prompts not a control for unsolicited character |
| Listening / model-disabled ablation | `3b97818eaa5c01facfce07564a39e6f743ef627c` | `hybrid-listening` with Qwen, and actual `ListeningDisabled` adapter |
| Legacy checkout | `8e89aff4ca6f3c007b16a1961c869880d7254fbc` | `hybrid-gambit`, `hybrid-legacy`, Qwen; Gemma on legacy separately |

Ollama 0.40.3, localhost only; Qwen `qwen2.5:0.5b-instruct` at manifest `a8b0c51577010a279d933d14c2a8ab4b268079d44c5c8830c0a93900f1827c67`; Gemma `gemma2:2b` at `8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7`. Initial concurrent Gemma trials encountered transport errors, so do not score those attempts as conversational misses. These comparisons do not judge the neighboring branches across all their features or all visitor types.

## What actually happened

- The native and both offline controls did not substantively take up the mixed favor and observation. None of the tested model comparators fully covered both acts. Scientist-first Qwen said “I am a scientist, not a handyman” and skipped the observation. Legacy Qwen took the visitor to be asking for medicine. Gemma on the legacy retry attended to the slide but assumed it had been removed; it skipped the box.
- The tested Qwen scientist and listening branches did not make use of the correction. Some other replies registered the mismatch or fact that there was a film, but did not distinguish the withdrawn inference from the new independently reported repeat. Legacy Gemma still solicited further explanation of the supposed phenomenon on the retracted path.
- Narrow authored continuation, **opt-in and model-free**, grants the ordinary request without saying it was executed, then asks whether the visitor saw the change. For a directly reported repeat: “Twice is worth our attention. I'd compare it with another specimen kept under the same conditions.” For the retraction: “Then that is not evidence of a change. Better to put the record right before we put a theory in it.” The explicit closure yields a plain acknowledgment, not a new topic. It does **not** yet pick a satisfactory new subject on the differently phrased invitation. Initiative is not credited.
- On the 18-turn transfer, the new path responds to both paired practical requests, distinguishes a repeated movement from a withdrawn claim, answers the two explicit next-step questions differently, and notices a third visitor's sore wrists. The original offline build falls to repair on those seven turns. The new build declines the two quoted/negated requests instead of pretending to help, but still misses what the visitor actually asked. Those are not counted as successes.
- In eight live adaptive turns as bellfounder Matthew Rook, the doctor asked about direct observation, then suggested a controlled comparison. He had no opinion when asked whether to use a matching frame or a loose needle. He also missed a correction naming the object (“The needle never moved”) rather than saying “it.” The subsequent open question about recording the result failed too. That is the important next defect, not evidence to add more fallback lines.
- 80 unit tests passed, including seven rejoinder tests. The unchanged default `hybrid-offline` mode emitted all 24 prior pilot replies unchanged. Historical film fidelity, open-ended 120-turn quality, spontaneous initiative and cross-session memory were not evaluated here.

## Why this narrow addition

Direct source check: the runnable PARRY restoration at `c2fdf40ec98ceee72d056867582c29cab791a6df`, `parry.py` functions `answer`, `answer1`, `answer2`, and `ansvar`, tries the active narrow subject then falls back to its parent, and distinguishes response selection from topic exhaustion. In pinned ChatScript's `RAWDATA/HARRY/childhood.top`, a topic opener and its subordinate rejoinders have different permission to fire. Adopt the mechanism (a direct question makes a narrow line available; unrelated observations do not start an unrestricted story), not the source text or PARRY's psychopathology. See also [Colby, Weber and Hilf's paper](https://web.stanford.edu/class/cs124/colby_71.pdf) and the [Wilcox Suzette paper](https://github.com/ChatScript/ChatScript/blob/9f5eec4736ba22bd992a6498c1e0052e2a795125/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md). The companion legacy branch has separately transplanted 32 provenance-tracked lines; no proprietary bank or donor text was copied here.

Film-based writing goal, not playback evidence: the existing text index's P03 scene gives hospitality alongside demonstration, P04 gives concession of specific facts without surrendering the whole position, P05/P06 give businesslike speech and adjustments to the partner. [TCM's film/clip listing](https://www.tcm.com/watchtcm/titles/69663) and [the published score cue table](https://eprints.whiterose.ac.uk/id/eprint/118268/13/Tables.pdf#page=3) remain audiovisual seek references. Favor plain practical replies when appropriate. None of the new lines is film dialogue. The 450-event reconstructed biography is not a source of acquired memories in this change.

The deeper cognitive architecture remains deferred. This limited state records whether an unverified report in a current visit was stated, repeated or withdrawn; it does not verify the physical world or write biography. The selectors are intentionally narrow and have no general entity resolution, mixed-question composition, scene action, or spontaneous topic policy. Next: bind the evidence state to the actual reported object rather than assume a pronoun, require a distinct contrast or useful question for alternative proposals, and check fresh negative/quoted examples. Then isolate initiative on/off for the same branches using already existing gambits, so an answer to an invitation is not mistaken for autonomous initiative.

## Reproduce this candidate

From the repo, with Python only:

```bash
d=evaluation/evidence/2026-12-06-pach-rejoinder
python3 evaluation/pach_visit.py --mode hybrid-rejoinder-offline --cases "$d/heldout.json" --output /tmp/pach-heldout.jsonl
python3 evaluation/pach_visit.py --mode hybrid-rejoinder-offline --cases "$d/transfer.json" --output /tmp/pach-transfer.jsonl
python3 -m unittest discover
```

The base CLI mode and ChatScript path were not changed; select the opt-in mode explicitly. Raw unedited visitor exchanges and traces are alongside this report.
