# Follow through after proposing a sensory test

December 9, 2026. Experimental model-disabled mode. Parent:
`68e9048b66591b907cfc319be8a61a46a70da665`. No main or existing mode changes.

The previous sound/light inquiry could ask a pertinent question and then
stall when the visitor proposed how to test the explanation. This branch
adds one bounded conversational sequence: answer the test question, accept a
matching next-turn report as testimony, and say what it does and does not
establish. Echo controls cover shelves, curtains, and carpet; the reflection
control changes the observer's position. Report provenance survives the
rejoinder; neither the result nor the explanation becomes a world fact.
The elaboration gives Pretorius an initiative *within* a visitor-led topic,
not unsolicited speech. An unrelated utterance ends the opportunity.

## Results

- In the 53-turn diagnostic (frozen before implementation, SHA-256
  `594b3da4ea08919e01de58b1d5d902629dbb73d563f1cd15be15e1108c44ba8e`),
  repairs fell from 25 to 10. The changed routes are nine control answers
  and six result rejoinders. Quote, wrong cause, unrelated interlude,
  compound chair request, third-party report and negated report did not
  qualify where tested. Four downstream generic repair lines may rotate
  differently after a previously generic turn became substantive, without
  changing those turns' routes.
- One six-turn improvised visit was run and replayed against the parent.
  Repairs fell from 3 to 1; this is a separate, author-aware diagnostic.
  The first live run wrongly called the visitor's hum a tap. This wording
  was fixed and the same inputs were replayed without a further live
  qualification claim. The response to “There wasn't a second sound,
  Doctor. The hum just went on and on” was still a generic repair. The
  chair request with an explicit topic closure remained intact.
- 360 response-contingent control turns per arm: inputs, speech, routes
  and call counts identical (59/120 broader, 215/240 older repairs).
  272 tests passed. All turns were run locally on AMD EPYC 9V74 under Python 3.12.16 with zero model
  calls. No blinded or human ratings, broad improvement, film-performance
  claim, or promotion.

## Source transfer

[Wilcox's ChatScript basic manual](https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Basic-User-Manual.md)
uses rejoinders scoped to the preceding response. We use that scope to
bind a result to the precise comparison just discussed. [Tyndall's
Sound](https://emend.press/tyndall-original.html) describes furniture
damping a room's echoes. [Newton's Opticks, book I part I](https://www.newtonproject.ox.ac.uk/view/texts/normalized/NATP00033)
provides the period basis for angle-dependent reflection. These are
knowledge and structural sources, not imported speech. Performance was
consulted through the repository's text-based reference, not screened.

## Reproduce

Run in repo root with distinct empty paths:

```sh
python -m unittest discover -q
E=evaluation/evidence/2026-12-09-sensory-followthrough
python "$E/replay_regressions.py" /tmp/p15-daily09-controls
for mode in hybrid-integrated-sensory-inquiry-offline hybrid-integrated-sensory-followthrough-offline; do
  for cases in probes live-input; do
    python evaluation/pach_visit.py --mode "$mode" --cases "$E/$cases.json" --output "/tmp/$mode-$cases.jsonl"
  done
done
```

Gzip files preserve raw transcripts; `live.jsonl.gz` is the first
interactive run, `live-final.jsonl.gz` its fixed final wording replay.
