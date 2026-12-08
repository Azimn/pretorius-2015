# Consolidated main: practical clauses, farewells, and reciprocal reading

Initial consolidation: `8db0f1f7da2b0ae4ea8163a1607df8a90345dffe`.
Final matched baseline: `5e65625b10f327bf076584bb99e8c922b1dc851e`. Main advanced
during this work and already implemented initial follow-through changes. The candidate
preserves them and fixes residual gaps against the newer head. Neither main nor
the separate scheduler was changed.

## Observed failures

I role-played Mira Vale and Elias Pritchard in the actual default offline CLI.
The next turns were chosen after their current replies. He missed a request to
put down a bag when a visitor led with a reason, missed a parcel permission with
a time qualifier, and answered an exit with “Do come in.” He also confused a
qualified book/play recommendation with an errand, or honored “Never mind” but
didn't handle the visitor’s next distinct question. These are separate failure
modes; a changed route is not by itself evidence of a fully responsive turn.

The candidate keeps a recognized room permission after a marked reason. It
supports a few conventional location/time expressions and binds “it” only
when the immediately preceding clause names the item explicitly. A genuinely
answerable request does not disappear simply because the visitor heard both
short permission phrasings already. Claims and questions the engine did not
understand remain unhandled. No physical action is claimed.

Explicit departures take priority over a closing “Good evening.” A legitimate
new taste question can follow a deliberate subject closure. Claimed authority,
actual errands, quotes and hypotheticals are not licensed by these changes.
If Pretorius asks about reading, a genre reply inside a conversational turn can
receive a specific answer using the last spoken question, not a guessed topic.
This is a bounded extension to the newer main’s existing reading handler.

> **Visitor:** The station clock is slow, so may I put down my umbrella by the bench?
>
> **Main:** Which part do you want my opinion on?
>
> **Candidate:** By all means. It needn't stay in your hands.

## Results

| Run | Turns per arm | Generic repairs, baseline → candidate |
| --- | ---: | ---: |
| Two baseline-improvised visits, matched replay | 15 | 6 → 2 |
| Fixed controls authored before the patch, including negatives | 16 | 12 → 5 |
| The prior 100-visitor evaluation, historical matched replay | 1,000 | 877 → 873 |

In the 15-turn replay one false errand refusal also became a scoped answer.
In the 16-turn run, the room request is now honored even when a separate
question is unresolved, and the role/real-errand controls remain refusals.
The matched replay holds visitor inputs fixed after the original interaction,
so it does not claim improved human experience or fresh conversational quality.
All arms ran with zero model calls and 487 regression tests passed on the
candidate. One more genuinely live diagnostic, Agatha Ward, is archived from
an interim build from before the final period-farewell adjustment. It showed
practical uptake but an unsupported question about the latch and an unsupported
personal follow-up about vanity. Both are still outside this patch.

Reproduce from the repository root with a new output path:

```sh
python -m unittest discover
python evaluation/pach_visit.py --cases evaluation/evidence/2026-12-07-consolidated-room-recovery/fresh-controls.json --output /tmp/room-recovery.jsonl
python evaluation/pach_visit.py --cases evaluation/evidence/2026-12-07-consolidated-room-recovery/live-cases.json --output /tmp/room-live-replay.jsonl
```

Use `gzip -dc` to inspect transcripts. The 1,000-turn inputs come from the
previous 100-visitor evidence bundle, grouped by visitor ID; not an unseen
test after the previous findings. Conversation qualification remains open.
