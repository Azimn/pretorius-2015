# Pretorius 2015: integrated social habits, Dec 6

**Outcome:** The opt-in candidate was fully responsive on **55/120** newly authored, response-contingent turns vs **14/120** for the preceding ordinary build (**3.93×**). This is an author-aware development comparison, not a passed gate. Eightfold on this denominator is **112/120**. On the more demanding earlier visitors the new build scored **15/240 full**, versus **0/240** full for control; that ratio is undefined, not infinite. Neither the requested improvement nor the sustained-conversation release requirement is met.

## What ran

Pinned control `453fdd238d7d322d67ee2580508b113da364db94`; candidate `hybrid-integrated-habits-offline` lives in this commit. The new route emits only original authored text and never calls a model. The same individual and normal offline path remain available. It uses:

- Alpha's reply-dependent holders for an offered chair, a visit mentioned in a letter, illness follow-up, and invitations, with expiry and ability to change the subject.
- ALICE-style normalization of a short reply or correction, without treating a backchannel as agreement or a relative's report as the visitor's own.
- Anna's ordinary social material (craft, occupation, hobbies) as a pattern for authoring, not donated personality.
- DOCTOR's distinction between a higher-priority practical request and a lower-priority social cue, without its blanket reflection. Two clear requests can receive two answers on one turn; quoted, speculative or unknown content isn't credited as answered. Closed topics cannot supply a later rejoinder. No dialogue or code imported from donors; provenance in the [donor atlas](../../../research/rule_donors/atlas/README.md).

Context is in-session; the new layer does not turn visitor reports into durable facts or claim execution of physical actions. The legacy memory route was checked through its public entry point. Rendered speech stored in history matches actual replies; abstentions and unhandled clauses are separate trace fields. This is an allowlisted experiment, not general proposition understanding. It does not add proactive initiative or change lifetime.

## Real scores

A single nonblind assistant inspected actual replies and the context above them. **2** addresses the central move and all direct questions or binding constraints; a peripheral aside may go unmentioned. **1** answers only some material or supplies a relevant but incomplete answer; **0** misses, contradicts, or only asks a stock generic clarification. Score is relevance, not film fidelity or a human preference vote. Raw route labels never substitute for scoring. The newer scripts use four unfamiliar period visitors, each 30 turns. Their bounded policy takes the next step based on actual engine output, so both arms have the same profiles, goals and policy, not identical words on every turn. The author saw both banks. Two older four-visitor 120-turn regressions and the frozen matched 32-turn script provide complementary controls. Fixed transfer inputs were written before the new rules; they were subsequently inspected for integration bugs, so the final figures are not blind holdout. The nine-turn coach-clasp encounter was improvised in response to the candidate's actual replies, then replayed verbatim against control; it isn't part of either 120-turn total.

| Suite | Previous: full / partial / missed | Candidate: full / partial / missed | Stock repairs previous → candidate |
|---|---:|---:|---:|
| 120, new development visitors | 14 / 2 / 104 | **55 / 6 / 59** | 104 → 59 |
| 240, previously frozen response-conditioned visitors | 0 / 5 / 235 | **15 / 4 / 221** | 235 → 221 |
| 32, fixed transfer | 0 / 0 / 32 | **24 / 1 / 7** | 32 → 7 |
| 9, improvised encounter then matched control replay | 0 / 1 / 8 | **3 / 4 / 2** | 8 → 2 |

The 120-turn score is 45.8%, not near 85%. A small or zero control count can inflate or invalidate the ratio. Continue reporting absolute scores on the same suite. Require two independently frozen 120-turn adaptive trials, independent voice judgment, and no material regressions before promotion. No new audiovisual pass or claims of actor delivery; original text authoring used the project’s scene and register reference.

## Examples from execution

- Visitor: “May I keep my parcel by the door? Could I take a chair here?” Candidate: “By all means. It needn't stay in your hands. Certainly. Sit down.” Both requests received permission. No action receipt was invented.
- Visitor: “Shall we talk of something else? Do you like the theatre?” Candidate: “Very well. We needn't speak of it. Yes. I prefer a play that leaves a little work for the audience.” Topic closure did not erase the incoming question.
- Visitor: “He means to come on Sunday instead.” This came immediately after his reaction to a letter: “Will you be glad of the visit?” The same short statement without a relevant preceding reply does not use the letter rejoinder.
- Persistent failure: in the live visit the engraver says the clasp works off the door but fails when hung, then explains he has already repeated the test with a different hinge. Pretorius still files neither statement as relevant evidence. His theoretical answer on a single observation then fails to hold up in the actual exchange. On the old 240 turns, changes were concentrated on arrivals, farewells, and a few acknowledgments. Next experiment should carry concrete observations, correction, and a related question across intervening material without accepting any stray term as a topic trigger.

## Reproduce

Python 3.12.16. No installed model used. From repository root:

```sh
E=evaluation/evidence/2026-12-06-pach-habits
mkdir -p results
python -m unittest discover
python evaluation/pach_habits_compare.py --visitors "$E/visitors.json" --transfer "$E/transfer.json" --output results/published
python evaluation/pach_habits_compare.py --visitors evaluation/pach_adaptive_goals.json --transfer "$E/transfer.json" --output results/published-reused
python evaluation/pach_integrated_compare.py --output results/frozen
for mode in hybrid-integrated-ordinary-offline hybrid-integrated-habits-offline; do
  python evaluation/pach_visit.py --mode "$mode" --cases "$E/live-input.json" --output "results/live-$mode.jsonl"
done
mv results/live-hybrid-integrated-ordinary-offline.jsonl results/live-ordinary-matched-replay.jsonl
mv results/live-hybrid-integrated-habits-offline.jsonl results/live-habits.jsonl
python "$E/score.py" results > results/relevance.csv
```

Cli replay uses `visitor` and `mode` metadata; subsequent replies are unchanged (the live result archive preserves the separate original receipt format). **192 tests** passed (12 new). Re-ran **2,395** existing five-arm comparison rows; same inputs, visitor decisions, speeches, routes and metadata after removing elapsed milliseconds only. The new, old and fixed arms plus the live pair made **0 model calls**. These checks are not CI or human-voice qualification. Timings were captured but not compared as a performance qualification claim.
