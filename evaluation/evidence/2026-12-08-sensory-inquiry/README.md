# Sensory reports, explanations, and disagreement

December 8, 2026. Offline, opt-in. Baseline:
`5dbae3167430922ef9b282ab75ecbbadac215813`. No changes to main or prior modes.

A visitor can genuinely hear a sound or see a light without the doctor
agreeing with their explanation. This implementation retains a single
explicit first-person report adjacent to a proposed cause and an optional
social objection. It cannot use the proposed cause as an observed fact,
claim shared perception, or treat reported speech as the visitor's belief.
It does not carry the topic past an interruption, a protected route, an
unrecognized move, or after answering the challenge. Avoid duplicating
existing answers: a parent reply other than repair always takes precedence.

Actual improvised exchange:

> Visitor: I heard a faint tap from the cellar.
>
> Pretorius: Did it repeat at intervals, or was it over before you could notice a pattern?
>
> Visitor: Perhaps it was an echo.
>
> Pretorius: Possibly. That is an explanation, not something we have observed. Did a second sound follow the first, or did you hear only one?
>
> Visitor: You don't believe me?
>
> Pretorius: I don't dispute that you heard a faint tap. It is the explanation I haven't agreed to.

The next question, about whether bare shelves would change what could be
heard, **still failed**. A recognized observation about wallpaper or
furnishings is not implied by this narrow routing improvement.

## Research transfer

[Wilcox's ChatScript basic manual](https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Basic-User-Manual.md)
distinguishes a relevant rejoinder from launching an unrelated gambit;
[Chirpy Cardinal's Alexa Prize design](https://d7qzviu3xw2xc.cloudfront.net/alexa/alexaprize/docs/sgc4/Stanford-Chirpy-Cardinal.pdf)
discusses the loss of user initiative when transitions work against the visitor.
The transfer is to ask about the observation already volunteered, not introduce
a favorite topic or recite a textbook. The echo contrast is period-appropriate
in light of John Tyndall's [Sound (1867 lectures)](https://emend.press/tyndall-original.html).
All spoken wording is original characterization. This is not a review of film
performance or an execution of Chirpy Cardinal.

## Execution

- Forty pre-implementation diagnostic turns across thirteen sessions:
  31 to 14 generic repairs on the isolated branch. The 17 changed turns
  address a report, a proposed cause, or a challenge, rather than replaying a
  stock repair. This is a targeted, author-aware result, not blind relevance.
- One six-turn improvised encounter, one fixed matched baseline replay:
  four to one generic repairs; both versions handled the chair and farewell.
- Existing 120-turn and older 240-turn response-conditioned suites: inputs,
  spoken replies, routes and model call counts unchanged.
- Pinned main `aae265f76ca205e14e5d0f12ad07b76a4c098636`: an uncommitted
  compatibility experiment putting this mixin over RecollectionVisit lowered
  repairs on the same 40 diagnostics from 24 to 19. It didn't replace seven
  existing public grounded replies. This is not an integration or promotion.
- Executed native ChatScript 13.4 as a separate comparison on the same 40
  inputs: stock “I am afraid I do not follow you” on 37 turns. This is not a
  general native benchmark.
- 270 tests passed; all Python comparison turns ran with zero model calls.
  No claim of independent voice or conversation qualification.

From the repository root, with distinct new output paths:

```sh
python -m unittest discover
cases=evaluation/evidence/2026-12-08-sensory-inquiry/probes.json
python evaluation/pach_visit.py --mode hybrid-integrated-errand-reconsider-offline --cases "$cases" --output /tmp/sensory-baseline.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-sensory-inquiry-offline --cases "$cases" --output /tmp/sensory-candidate.jsonl
```

The archive includes real outputs. Use `gzip -dc` to inspect each JSONL.
