# Use the visitor's correction instead of asking them again

December 10, 2026. Opt-in, model-disabled. Parent:
`ae1af5d7810db7c2677953e01591ffa383f80bda`. Main unchanged.

Edith told Pretorius there was no second sound after he asked about the
difference between the original noise and what followed it. He returned a
generic question. The candidate treats that answer as a scoped rejoinder
to the actual comparison. It can take up an explicitly reported continuous
sound, or just the absence of a distinct return, without inferring that sound
never reflected. The record remains visitor testimony, not a world fact.
A different speaker, question, new subject, or real interruption cannot
activate the rejoinder. Existing substantive parent replies take precedence.

**Tested result:** 11→6 generic repairs over 63 matched diagnostic turns,
with five activated corrections. The cases were frozen before coding
(SHA-256 `8d0e4570ef09456a5ef0c3bac46175c83ed2043a8b48c24b006ddf70587411d8`);
Edith is a known miss, not held-out evidence. The follow-up recognizes an
unambiguous two-clause correction, not arbitrary compound inputs. Quote,
question, unrelated clause, light thread, mixed chair request, closure and
interrupt controls were all outside the new route.

In a separate seven-turn live, author-played visit (matched parent replay
3→2 repairs), the hall keeper said, “There was no second sound, Doctor.
It just carried on.” Pretorius replied: “One continuous sound, then.
That disposes of the second sound I was looking for. I shan't call it an
echo on the evidence of a curtain.” He still missed “Then what else might
it have been?” and a differently worded closing request for a seat.
This is a single targeted repair, not sustained conversation.

**Repetition audit:** the two arms spoke identical text on 360 earlier
response-conditioned controls, with identical inputs, routes and call counts.
On both arms 274/360 turns used one of just three generic repair lines
(104 “Which part …”, 90 “What is it …”, and 80 “Put the difficulty …”).
Broad set was 59/120; two older cohorts 215/240. Rotating the same three
lines isn't the issue. Next comparison should measure whether an unchanged
donor or its actual clarification/rejoinder mechanism replaces whole runs
of generic replies on unseen topics, rather than adding more surface
variants. No broader improvement, film-performance or human claim.
274 unit tests passed, zero runtime model calls.

The transfer is from the checked out [ChatScript 13.4 basic manual](https://github.com/ChatScript/ChatScript/blob/8ff9006b5ddee13a067a39285ba50744f6ba7089/WIKI/ChatScript-Basic-User-Manual.md)
and [Making It Real](https://github.com/ChatScript/ChatScript/blob/8ff9006b5ddee13a067a39285ba50744f6ba7089/WIKI/PAPERS/Paper-ARBOR-MakingItReal.md):
scope a rejoinder to the exact preceding output. This patch is original
dialogue and code, not an upstream donor execution. [Tyndall's Sound](https://emend.press/tyndall-original.html)
describes room furnishings damping echoes; the speech deliberately leaves
the explanation open. Film reference consulted as text; no screening.

Run in repo root:

```sh
python -m unittest discover -q
E=evaluation/evidence/2026-12-10-acoustic-correction
for mode in hybrid-integrated-sensory-followthrough-offline hybrid-integrated-acoustic-correction-offline; do
  for cases in cases live-input; do
    python evaluation/pach_visit.py --mode "$mode" --cases "$E/$cases.json" --output "/tmp/$mode-$cases.jsonl"
  done
done
```

The regression runner is the December 9 sensory-followthrough
`replay_regressions.py`, with the comparison arms changed to
`SensoryFollowthroughVisit` and `AcousticCorrectionVisit`. Gzip files preserve
raw matched, live and broader transcripts; elapsed fields are not equality
criteria. Tested under Python 3.12.16 on AMD EPYC 9V74.
