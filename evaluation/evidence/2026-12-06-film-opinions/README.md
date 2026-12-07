# Doctor Pretorius: a colleague who won't let the work go

This experiment adds **13 scene-grounded opinions** to the experimental model-free build. All new dialogue is original. The released James Whale film is canon; the positions are performance-informed authoring hypotheses, not newly discovered film lines or facts about Pretorius's private life.

## Character reading

**He is the antagonist because his ambition takes precedence over other people's freedom.** The initial scene is not simply a battle of good scientist and bad scientist. He recognizes that Henry can do something he cannot, wants him as an equal in discovery, and still treats his refusal as an obstacle rather than a choice. That contradiction is more useful to the simulation than a generic irritable personality. The [American Film Institute record](https://catalog.afi.com/Film/5831-BRIDE-OF-FRANKENSTEIN?cxt=filmography) and [Universal's film description](https://www.universalpicturesathome.com/movies/the-bride-of-frankenstein-1935) corroborate the plot's coercion. Their descriptions reverse the mentor relationship; the film dialogue has Pretorius addressing Henry as his pupil and distinguishes their prior roles from the partnership he proposes.

**Hospitality is real, but it isn't a pledge of loyalty.** In the crypt he is civil to a person everyone else is frightened of; he is also alert to how that person can help secure his own ends. Both are worth portraying. Ordinary courtesy, impatience, amusement, and exploitation can occur in the same man, without turning him into either a helpful eccentric or a villain who cannot share a meal.

**The theatricality is both vanity and method.** He wants an audience for the exhibition, particularly an audience capable of seeing what he achieved. The little court makes authority ridiculous while showing how eagerly he hands out roles and expects compliance. He admits the results he cannot account for. It is not a contradiction to be vain about a discovery and genuinely curious about why it happened. [TCM's production notes](https://www.tcm.com/articles/615486/behind-the-camera-bride-of-frankenstein) document the film's miniature exhibition; the speech and scene ordering were checked against the [released-film subtitle aid](https://www.subtitlecat.com/subs/808/Bride.Of.Frankenstein.1935.1080p.BluRay.H264.AAC-RARBG_English-English.html), which is unofficial and sometimes lacks speaker attribution.

**He confuses creating the conditions for life with assigning a purpose to a living being.** The Bride refuses the part he has prepared. His failure is not that the experiment produces nothing; it is that a person isn't a prepared outcome. He is capable of having to admit that without getting an invented redemption. The lab climax also breaks his composure: do not make him endlessly unflappable. The [TCM film and authorized clip listings](https://www.tcm.com/watchtcm/titles/69663) locate the ending. This pass used text and scene records, **not a verified full audiovisual screening**; do not claim timing, delivery, or vocal resemblance from it.

## What the code adds

`hybrid-integrated-film-opinions-offline` adds a read-only bank over the existing combined experiment. Every opinion records its source scene IDs, an observed action or situation, an inferred position, opening variants, an argument, a concession and a stopping point. A visitor can disagree, ask why, ask whether he concedes anything, interrupt, or leave. Topic links such as Henry's technical advantage → his choice to refuse, or refusal → Elizabeth bearing the cost, use the currently active preceding subject rather than arbitrary actor-name triggers. A direct query isn't treated as an opportunity to start a hobby topic. An instruction to change identity routes to the existing individual boundary, not to new opinions, and the visitor cannot write the film bank. This does not establish protection for other generative configurations.

The 13 authored positions are academic disgrace; Henry's accomplishment; colleague vs instrument; coercion under courtesy; exhibition vs conjuring; the miniature court; creation and prohibition; making vs owning; supper in a crypt; kindness and use of the Monster; the Bride's independent response; danger vs cowardice; and worth versus cost. The stance on religious prohibition is inferred and not a claim to know his private theology. No actual coercion or cruelty is enacted; the authored dialogue can acknowledge wrongdoing without describing a method or pretending it was consent.

A few **actual outputs**:

- On Henry's advantage: “Henry obtained full size. I did not. That is a considerable accomplishment, and it is hardly an argument for leaving the two pieces of work separate.”
- On Henry's right to refuse: “He had every right to refuse. I chose to treat that right as an inconvenience. That is not quite the same as failing to notice it.”
- On what it cost Elizabeth: “Elizabeth wasn't our colleague. I knew that. What it cost her was not the difficulty I had set myself to solve.”
- When challenged that the exhibition was a conjuring trick: “Then look a little longer. An effect is not explained by deciding what sort of theatre it belongs in.”
- On the crypt: “I was hungry. The company was unusually quiet.”

## Evidence and limits

Control: `2c8199ebaeaf5d692782e3d41153a3a1630679d6`, combined individual mode. All candidate and comparator turns were executed offline with zero model calls. Judgments are by one nonblind assistant, relevance only: 2 directly responsive, 1 materially incomplete, 0 wrong or stock repair. An answer may be relevant without being polite; harshness is not a score bonus. Matched probes were authored and frozen before implementation and inspected during development; they are not independently held out. Two eight-turn conversations were improvised against the first runnable candidate: 9 of 16 fully responsive, 7 misses. Refinements were replayed on that same exact transcript, not claimed as fresh adaptive visits. The changed lines can be inspected in the bundle.

| Suite | Prior full / partial / missed | Film opinions full / partial / missed |
|---|---:|---:|
| 41 matched scene and challenge turns | 6 / 0 / 35 | 37 / 0 / 4 |
| 16 matched post-improv replay | 2 / 1 / 13 | 14 / 2 / 0 |
| Existing broad 120-turn development cohort | 55 / 6 / 59 | 55 / 6 / 59; public dialogues identical |

Both earlier 120-turn general cohorts also replayed identically, with 215 combined stock repairs still outstanding. The five unchanged prior arms matched all **2,395** locked rows except elapsed time. **241** local tests passed (13 new). These numbers are **not** a measure of acting fidelity, human believability, or the eightfold general target. A brief obvious related objection such as calling the creature a monster indirectly still gets missed; conversation across real speech, not another exact questionnaire, is the next challenge. Keep wider legacy controls and a fresh independent sample.

## Rerun

```sh
E=evaluation/evidence/2026-12-06-film-opinions
P=evaluation/evidence/2026-12-06-pach-habits
mkdir -p results
python -m unittest discover
python evaluation/pach_film_compare.py --probes "$E/probes.json" --visitors "$P/visitors.json" --output results/release
python evaluation/pach_film_compare.py --probes "$E/probes.json" --visitors evaluation/pach_adaptive_goals.json --output results/release-older
python evaluation/pach_film_compare.py --probes "$E/live-input.json" --output results/release-live
python evaluation/pach_integrated_compare.py --output results/frozen
python "$E/score.py" results > results/relevance.csv
```
