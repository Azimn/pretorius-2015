# Selective integration across Pretorius branches

Inventory at `aae265f76ca205e14e5d0f12ad07b76a4c098636`, December 8, 2026.
Of 47 named remote branches, main is the baseline, 39 branch heads already
have their history in main, and seven have divergent commits. Ancestry does
not prove a feature is active; the run below exercises the default runtime.

| Divergent work | Decision |
| --- | --- |
| `a221118`, Emora-informed native continuity (PR #19) | Integrated the native follow-through, without adding Emora to runtime; fixed the outstanding emitted-story bookkeeping bug. |
| `a2664fa`, quality pass 2 | Integrated scoped actual answers and omitted-question completion. Does not replace private or authority routes. |
| `061de94`, consolidated repair fixes | Integrated the distinct room, reading, and farewell behavior; kept current main's broader recommendations and greeting recognition. |
| `aa0f7f6`, final-consolidation branch | Used its repair-invited reading precedence, not a second copy of the overlapping room/taste patch. |
| `68e9048`, sensory disagreement | Integrated the bounded report/cause exchange; it can now continue a verified existing visitor-report acknowledgment without overwriting it. |
| `342126e`, public anecdotes | Reused disclosed interests for one public story, without interrupting an active private or public story. |
| `a2d08ae`, initiative audit | Added as evaluation only; repaired streak reset at each visitor; it is not a conversation quality score or a runtime feature. |

Already active: Commons obligations and grounding, sustained initiative,
original authored recollection, public narrative, donor-informed repair and
the Emora research comparators. Do not replace the default with the Emora
comparator. Upstream publications and implementation provenance are recorded
in the component documents. No whole third-party corpus is imported.

## Verification

- 556 tests passed locally. Story regression: an emitted public detail now
  counts as a telling. “Tell me that story again” gets a different telling;
  “You have told me that story before” no longer reduces trust or blocks it.
- Exact same 1,000 historical visitor inputs versus current main: repairs
  **792 → 717** (modern 408 → 368, Victorian 384 → 349). No old non-repair
  route became a repair. 75 repairs became scoped responses and nine partially
  handled habit turns gained an answer. This is routing evidence on previously
  seen inputs, not a fresh naturalness score. Spot checks still found some
  exchanges where the secondary clause goes unaddressed.
- 32 targeted transfer and control inputs: repairs **19 → 5**. Tested legal
  topic return, prior story acknowledgement, distinct witnessed light/sound,
  quote and authority controls, permission after a reason, and a volunteered
  public anecdote. These are development diagnostics; zero model calls.
- Same-build Emora continuity switch: 44 extended diagnostic turns fell from
  22 to 6 repairs; 28 compact diagnostic turns from 11 to 2. Exploratory
  84-turn set stayed at 56 repairs. Compare mode is retained.
- Fresh ten-turn live Tabitha visit: “Have you ever tried painting?” worked when
  repeated alone, followed by a telling, retelling, and “Quite right. I am
  becoming an intolerable old bore.” A prefaced version, the visitor's joke about
  the wall holding a grudge, and a subsequent question about advice still failed.
  This is not a completed voice or human conversation qualification.

Reproduce fixed controls with the default, without time-driven initiative:
`python evaluation/pach_visit.py --cases evaluation/evidence/2026-12-08-best-transfers/cases.json --output /tmp/best-transfers.jsonl`.
Run `python -m unittest discover` and
`python evaluation/alexa_prize/native_thread_replay.py /tmp/paired-thread.json`.
For the matched 100-visitor replay use the existing private evidence bundle;
do not commit its full contents or outputs.
