# Hourly authored dialogue intake: the reason after a refusal

Compared Dot baseline `91cedf9bedbc92f5b2dee938ca245e6d3e84f8c4` and
parallel Versatile Opinions `469520e108a664fbee7e76d999fc70f78a08ea10`
against two hourly authored batches (12 packets each, 72 opening variants).
Each opener ran in a fresh visit with its designated follow-up on the next
turn: 144 executions per build. Both controls routed 70/72 openers and all
72 follow-ups to repair. The two recognized openers were the coat request and
the gin refusal. These are route counts, not independent naturalness scores.

## Adopted: friction-02, a favor isn't an order

Preserve the existing refusal. Enable the opt-in candidate to recognize a
direct, first-person reason on the very next turn when a politely phrased
request to fetch or bring a coat or umbrella actually received that refusal.

> Visitor: Would you fetch my coat?
>
> Pretorius: No. I have my own work this evening.
>
> Visitor: My ankle is injured.
>
> Baseline: Which part do you want my opinion on?
>
> Candidate: That's different. Where did you leave the coat?

Pretorius reconsiders on hearing a reason. He doesn't claim he fetched anything
or promise to act. The trace explicitly records conditional willingness and
no action. A reported or imagined injury, quotation, third-person report,
unrelated topic, multiple utterances, order, and cold disclosure cannot use the
contextual responder. Unmatched requests about unspecified things or a hat are
not expanded here; those two original variants still miss.

Across the 144 batch rows, precisely one follow-up left repair. In the 27-turn
focused set, the coat and an umbrella transfer activated; all other cases
did not. The broad 120-turn dialogue comparison was identical in input,
speech, route, and model calls. Both suites made zero model calls. All 265
unit tests passed. This is author-aware engineering evidence, not independent
film fidelity or broad conversation improvement. The main launcher and the
parallel Versatile Opinions branch were not changed.

The reply and tests are adapted from original characterization, not film
dialogue. The route matrix records the rest of the intake without importing
unreviewed packets. Next candidate: separate a visitor's reported sound from
a conjectured cause while respecting speaker ownership. Do not infer that
the doctor actually heard anything.

## Reproduce the focused comparison

From the repository root, use distinct new absolute output paths:

```sh
python -m unittest discover
cases=evaluation/evidence/2026-12-07-hourly-intake/coat-controls.json
python evaluation/pach_visit.py --mode hybrid-integrated-evidence-return-offline --cases "$cases" --output /tmp/coat-baseline.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-errand-reconsider-offline --cases "$cases" --output /tmp/coat-candidate.jsonl
```
