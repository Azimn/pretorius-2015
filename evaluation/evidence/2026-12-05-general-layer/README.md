# Review of the submitted general conversation layer

**Acceptance:** useful no-stall and ordinary speech work; not a replacement
for the published default and not a demonstration of generalization.
The imported commit and its original scripts/transcripts are unchanged.
The narrow integration is opt-in, preserves the existing authored scene
ordering and story/register handlers, and is independent of the proposition flag.

- Submitted outer archive SHA-256:
  `5f33e9d5c63e0887775608225fbe693107c7cb8aafe567122a11588572f49eab`.
- Published comparison parent: `f33a5552594bc94452210254eb1ee831925cadf8`.
- Replayed the original controller on its `59ba8f6` basis; tested the integrated
  candidate on the newer parent. Both ran the pinned ChatScript 13.4 engine
  `8ff9006b5ddee13a067a39285ba50744f6ba7089` with fresh sessions.

## What was verified

The 203 matched turns comprise the five submitted sets, 24 entirely new
turns authored before opening the handoff scripts, and the earlier 24
film-informed prompts (reused as regression, not held out).
Neither the submitted candidate nor the integrated candidate produced an
empty reply or the exact old stock line. The integrated candidate's
default-off control additionally matched all 404 previous published replies
exactly. The Python regression suite has 60 passing tests.

The general controller tries each sentence for grounded replies; the final
fallback is emitted once in ChatScript's post-pass only if there was **no**
native response to any sentence. The first integrated attempt still produced
11 volleys with multiple generic replies. The final code produced no such
volleys. Multiple targeted responses are intentionally still possible and can
duplicate greetings or farewells. Rule provenance is emitted by the test
harness without inserting diagnostic text into the spoken output.

| Set | Turns | Previous native stock line | Integrated last-resort turns |
|---|---:|---:|---:|
| A | 36 | 30 | 2 |
| B | 34 | 28 | 7 |
| C | 32 | 28 | 5 |
| D | 33 | 28 | 24 |
| Earlier adaptive visit, replayed native-only | 20 | 13 | 7 |
| New held-out set | 24 | 18 | 11 |
| Earlier film-informed regression set | 24 | 9 | 8 |

The previous-native column is the newer research branch, **not** the user's
older main-based 19/20. The right column is exact route instrumentation,
**not** a count of all unresponsive replies. For example, an umbrella's
ferrule falling off triggered a farewell; the reply came from a targeted
rule and so does not count as a fallback. The glass/stopped-clock tests,
new inputs and transcripts remain separate from tuned A/B/C.

The combined `--general-layer --proposition-visit` process really executed
six fixed turns. It took a proposal, permitted an interruption and returned
to the original story. It also mis-scoped “no glass, while a second actress
stood behind it” as negating the performer, and gave an irrelevant response
to a tea request. This is an integration smoke run, not evidence of good
adaptive conversation or film fidelity.

## Reproduce

From a fresh disposable ChatScript checkout, use:

```sh
python evaluation/authored_interview.py --chatscript /path/to/pinned-13.4 \
  --output general-review --general-layer --native-route-trace \
  --probe-file evaluation/evidence/2026-12-05-general-layer/cases.json
```

The new runner also executes its 43 built-in smoke turns. The table excludes
those to keep all three compared candidates aligned. Omit `--general-layer`
to run the default scene control (pass `--scene-batch`). The
`native-matched.jsonl` contains the 203 aligned transcripts and final route
receipts. No provider credentials, visitor data, or film lines are copied.

## Next

Keep the post-pass guarantee and original smoke evidence. Fix wrong
matches by attribution and pragmatic intent, then add open referents for
visitor-owned stories: a remembered entity, a bounded relative time and a
question currently under discussion. Test elliptical contrasts and
corrections without treating an old mention as a newly affirmed claim.
Freeze different visitor scenarios before touching the next rules; then
run an actual adaptive visitor, not just the scripted replays above.
