# Answer the question he actually asked

Research checkpoint only. The broader Victorian-visitor comparison is the
reason for this experiment, not its acceptance test: even the strongest
separate practical-dialogue build answered only 19 of 120 turns fully.

This change adds an opt-in answer handler to the existing native scene visit
rather than replacing the native dialogue rules. A question the engine
actually emits can open one immediate answer slot. The initial families are
a last-known location and what the visitor saw. It accepts a short full
statement or location fragment, shifts first-person possessives into the
doctor's perspective, treats an explicit correction as a correction, and
doesn't promote uncertainty to knowledge. It does not handle new questions
inside a turn, write a permanent memory, or consult an unseen or stale
native reply. The slot expires on the following input. There is no network
or language-model requirement.

## What ran

- Four frozen micro-visits, **14 matched turns per arm** through the actual
  native scene CLI (ChatScript `8ff9006b5ddee13a067a39285ba50744f6ba7089`).
  The candidate changed four stock confusions into grounded responses
  (last-known place, correction, sighting, and uncertainty).
  It left every other reply identical. Three inputs without a licensed
  question did not trigger the new handler. This is a targeted route
  comparison, not a general conversation score.
- One fresh 7-turn assistant-led adaptive visit. The lost purse's reported
  place and correction worked on unfamiliar wording; the subsequent
  compound theatre question failed. After he asked what the visitor saw,
  he also missed the two-sentence response about a shadow and its failure
  to move: the bounded handler intentionally declined to infer how the
  later negation scoped. It did not sustain the resulting conversation.
- **404/404** previous native scene replies were identical with the new
  flag off. **65 unit tests** passed locally. The hybrid bridge was
  separately tested against the already-built native recovery source (9ec38c8,
  engine 9f5eec4). Two original spaced marker leaks returned no native
  candidate after the bridge change, while the positive apparatus rejoinder
  was unchanged. Unit tests exercise underscored, spaced, and embedded marker
  forms. See marker-receipt.json.
  Nothing here establishes audiovisual fidelity or a human visit.

## Reproduce

From a fresh disposable checkout of the pinned engine (not shared user
state), run from the repository root:

```sh
python -m unittest -q
python evaluation/authored_interview.py --chatscript /path/to/ChatScript \
  --scene-batch --interactive --pending-answers --output pending-live
```

In the same terminal type one line at a time, then `/quit`. The terminal
and `interactive.jsonl` log the actual output; the opt-in log includes the
selected route. Omit `--pending-answers` for the native control. Start a
fresh disposable engine user store per comparison visit. `frozen.json`
contains the inputs for the four fixed visits; `matched.jsonl` and
`adaptive-visit.jsonl` contain the verbatim replies.

The next move is to distinguish a second observation from a retraction of
the first claim, then carry that grounded context into the subsequent
question. A full held-out four-visitor comparison remains open.
