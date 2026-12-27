# Naming the missing referent did not rescue four conversation turns

December 12, 2026. Diagnostic only. No runtime change, no import, no promotion.

The December 11 replay suggested testing whether Pretorius fails because
he loses the referent, or because the response selector has no route for
the move. This experiment tests the cheaper first half: give the running
system an ordinary utterance with the visitor's intended referent stated
out loud. This is **a text rewrite, not a structured-state oracle**. It
provides a practical check without changing the matcher, so it cannot
separate missing authored material from material that exists but never
becomes eligible.

Started with the original prefix from the December 11 archive. For each
of four targets, replayed the same prefix in fresh sessions, then supplied
the original turn, an explicit clarification, or a contrasting topic
sharing some of its wording. The four targeted turns were selected from
known failures. They are not adaptive or held-out. The trace logs selected
or rejected route identifiers as emitted; an empty trace is not a dump
of every candidate considered.

| Target | Clarified subject | Daily, original and explicit | Main, original and explicit |
|---|---|---|---|
| Postponed activity | Take the walk after lunch instead of before breakfast | Identical stock repair | Identical stock repair, pivots to reading |
| Proposed change | Use a cooler oven to bake the doughy bread middle | Identical stock repair | Identical stock repair |
| Correction | Planning helps start work; it need not dictate what follows | Identical stock repair | Identical stock repair |
| Duration | Coin sat in the coat pocket for months | Identical stock repair | Identical stock repair, pivots to reading |

On each build all 12 target decisions were repairs with empty retrieval
and rejection lists, including all four contrasts. Within each probe,
the shared prefix was identical in speech and route across its three
arms. Across both builds, 168 actual replay turns, zero model calls.
The seven-turn acoustic positive control still invoked the tailored
correction on turn five: he addressed the continuous sound without
declaring the echo hypothesis impossible. All 274 branch tests passed.
This is an author-aware diagnosis, not an estimate of overall quality,
a human rating, or an audiovisual fidelity claim.

**Decision:** a better pronoun or antecedent guess alone is unlikely to
fix these four cases through the current text entry point. The next
experiment should compare a frozen inventory with a tiny authored family
for responding to a postponed plan and assessing an everyday proposal.
Instrument candidate eligibility separately, then contrast explicit vs
elliptical turns both with and without the valid responders. This tests
whether a structured referent is useful once a fitting response exists.
Do not route a cooler-bedroom question into bread, accept a visitor's
possibility as a settled fact, or send an unrelated gambit as an answer.

## Donor check

- Reviewed [PARRY port, matching self-topics in answer1](https://github.com/Jaasssoooonnnnn/Parry-the-Paranoid/blob/c2fdf40ec98ceee72d056867582c29cab791a6df/parry.py).
  Scoped topic handling suggests a way to select a suitable act after
  hearing the visitor's concern. No redistribution of its original data;
  no independent license verification for those data.
- Reviewed the GPL notice and history pattern in [ALICE continuation.aiml](https://github.com/drwallace/aiml-en-us-foundation-alice/blob/06bf75be7749424de9a3239958cca8e3fe2340eb/continuation.aiml).
  It is evidence of keeping recent material available, not of choosing a
  responsive next turn. No AIML copied.
- Reviewed the checked-out [ChatScript manual](https://github.com/ChatScript/ChatScript/blob/8ff9006b5ddee13a067a39285ba50744f6ba7089/WIKI/ChatScript-Basic-User-Manual.md)
  and engine MIT notice. Wilcox's rejoinders are tied to immediately
  preceding emitted output. The retained acoustic control fits that case;
  a visitor resuming their own plan several turns later is different.
  No claims about running the proprietary winning Rose bank.

## Reproduce

Python 3.12.16. Daily baseline before this evidence commit:
`dc0256884b6f89ad199a0d201c433305657c1924`. Main control:
`ce85356e785ed6375ded632e6a7754957809db1b`. Use clean worktrees at those
pins; the driver is in this evidence directory. Raw JSONL preserves runtime
trace and elapsed fields. The target JSON is a convenience extract.

```sh
E=evaluation/evidence/2026-12-12-referent-probe
python "$E/run.py" --checkout /path/to/daily --out /tmp/reference-daily
python "$E/run.py" --checkout /path/to/main --mode hybrid-integrated-conversation-recollection-offline --out /tmp/reference-main
python -m unittest discover -q
python evaluation/pach_visit.py --mode hybrid-integrated-acoustic-correction-offline --cases evaluation/evidence/2026-12-10-acoustic-correction/live-input.json --output /tmp/reference-acoustic.jsonl
```
