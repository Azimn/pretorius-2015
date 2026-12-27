# Ordinary proposal assessment: a working narrow responder and a failed visit

December 14, 2026. Experimental offline mode only. Baseline
`5fe1bf448afc729d615f726d80444b3d726f8cf1`. Neither main nor an existing mode
changes. No runtime model calls, new film analysis, or human ratings.

The previous study gave Pretorius an explicit referent for a visitor asking
whether a cooler oven would help bread bake through. He still repaired instead
of answering. Test one explanation: a suitable responder must exist before
reference resolution can change anything in this interaction.

The new responder requires a current visitor report of an underbaked loaf and
a supported cooler-oven proposal. One following elliptical question may
use the proposal. An explicit question can also refer directly to the reported
loaf. Changing subject, negating the proposal, quoting the question, or leaving
does not use the scoped state. No durable beliefs or learned memories change.
Already selected authored speech is not overwritten.

This adapts a design observation from [Bruce and Sue Wilcox's Suzette paper](https://github.com/ChatScript/ChatScript/blob/9f5eec4736ba22bd992a6498c1e0052e2a795125/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md):
a reply can answer, show it understood the topic, and give the visitor
something to say next without necessarily asking another question.
No donor dialogue or code copied. [Isabella Beeton, 1861, §1702–1703](https://www.gutenberg.org/cache/epub/10136/pg10136.html)
distinguishes cooking the center from hardening the crust. This supports
the possibility the character proposes, not a diagnosis or a specific
temperature/time. The proposed comparison is original.

## Execution

| Comparison | Result |
|---|---|
| Four frozen positive targets, including two elliptical follow-ups | 0/4 to 4/4 contextually responsive, author-coded |
| Seven frozen negative targets | No new route or changed reply |
| 360 historical replay turns | All public replies and trace fields other than timing matched |
| Seven-turn improvised visit, candidate first and then matched parent replay | All seven turns identical; five stock repairs, one partial greeting, one appropriate farewell |
| Python regression suite | 274 baseline / 276 candidate passed |

The fixed probes were frozen before implementing the recognizer but visible to
the implementer, not independent quality evidence. All raw rows include
actual runtime output. The improv visitor was not following a frozen script.
After the doctor asked what she wanted to find out, she clarified the
proposal in explicit terms, and he gave another repair. Her earlier
“The middle was dough when I cut it, Doctor” failed the observation form
because of the vocative. Since the episode did not bind, making the proposal
explicit was still of no help. This is a useful failure of a narrow recognizer,
not evidence that adding commas to one regex solves ordinary conversation.

The working fixed response reads: “It might, if the crust set before the
heat reached the middle. A handsome crust is an excellent alibi. Try the same-sized
loaf with a less fierce oven, and judge it by the middle this time.” It is the
same authored line for all admitted probes. Do not infer voice fidelity,
novel reasoning or response variety from these receipts.

## Reproduce

Python 3.12.16, AMD EPYC 9V74. From repo root:
```sh
E=evaluation/evidence/2026-12-14-ordinary-proposal
sha256sum -c "$E/probes.sha256"
python -m unittest discover -q
python evaluation/pach_visit.py --mode hybrid-integrated-acoustic-correction-offline --cases "$E/probes.json" --output /tmp/ordinary-proposal-base.jsonl
python evaluation/pach_visit.py --mode hybrid-integrated-ordinary-proposal-offline --cases "$E/probes.json" --output /tmp/ordinary-proposal-candidate.jsonl
python "$E/compare.py"
```
The compare script recreates compressed control receipts and compares the
saved diagnostic and visit receipts. Latency is incidental and not a performance
claim. Keep the mode opt-in. Next, test a shared bounded direct-address seam
across unrelated ordinary topic families, then use a fresh adaptive visitor
rather than count a repair on the same bread phrasing as generalization.
