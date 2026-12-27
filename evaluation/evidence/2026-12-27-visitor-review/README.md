# Broader conversational evaluation, 2026-12-27

Baseline: `6de4c607866873a626fd2efc99e58421b0a08f40`. The evaluator took the role of an ordinary visitor and chose follow-up messages after observing the real default RecollectionVisit runtime. This is an AI-led qualitative evaluation, not a human participant study. The runtime made zero model calls on every recorded turn.

## Results

| Measure | Original visit | Matched replay | Fresh visit |
|---|---:|---:|---:|
| Turns | 44 | 44 | 18 |
| Generic repair route | 32 (72.7%) | 7 (15.9%) | 13 (72.2%) |
| Fully relevant (2) | 7 | 28 | 4 |
| Partly relevant (1) | 4 | 9 | 1 |
| Irrelevant (0) | 33 | 7 | 13 |

Relevance ratings in relevance.jsonl are evaluator judgments, not independent ratings or an automated quality score. A repair is an actual route identifier. Non-repair does not imply a good reply. Only relevance was numerically rated; voice, naturalness, continuity and contribution were assessed qualitatively.

The original five scenes span ordinary greetings, a practical repair, literature and self-image, family news, and scientific disagreement. The matched replay freezes the input sequence and demonstrates local engineering improvement, not independent generalization. Some follow-ups were responses to the original reply and are no longer natural after the changed reply. The fresh three scenes (rail travel, music and hobbies, and relationships) were conducted after implementation, without tuning to the new inputs. They do not establish broader generalization. The current runtime fails the protocol's relevance and repair thresholds on both the matched and fresh sets.

## Evaluator observations

Voice: the strongest replies express a recognizable, dry, particular point of view. On Henry, "I have been pleased by his accomplishments and inconvenienced by the fact that they were his" combines affection, pride and rivalry. "A teacher's vanity is a complicated thing" develops that perspective instead of delivering generic advice.

Relevance and naturalness: recommending Hoffmann's *The Devil's Elixirs* actually supplies a book. Responding to a parent proud of and worried about a daughter acknowledges both emotions. However, "You're quite welcome" ignores the cold weather, and the clock advice appended with an unrelated thermometer anecdote reads like a forced association. The historical author opinions are authored characterization, not evidence about a historical person.

Continuity: Pretorius can now explain his own Queen anecdote and follow the clock standard through a sequence of questions. However, the replay repeats the identical sensory question after a restatement, and his fresh conversation cannot explain his own expressed objections to Faust's collaborator. He cannot reliably develop the subjects he himself raises. Greeting and acknowledgement routing also discards meaningful new clauses.

Contribution: repairs such as "I haven't quite followed you. Tell me, do you read much?" repeatedly redirect ordinary experiences into canned topics, including after the visitor mentions playing violin. The fresh visit found that the apparent improvement on familiar exchanges did not transfer to ordinary novel expressions. Replies vary from articulate to nearly unusable. This is not yet a believable general conversational partner.

## Reproduction and next round

Run `python evaluation/evidence/2026-12-27-visitor-review/replay.py` to replay the original inputs in a current checkout. Run `python -m unittest test_visitor_review_20261227 -v` for targeted regressions. The fresh transcript remains a separate discovery set; any subsequent tuning must use another unseen visit for evaluation.

Prioritize reusable handling of conversational propositions and follow-up references rather than simply adding more topic cards: acknowledge substantive clauses after greetings, continue visitor experiences after a repair or question, retrieve the existing person's repertoire under paraphrase, respond to questions about one's own previous assertion, and accept playful disagreement without losing the thread. Next evaluation should include fresh everyday experiences and explicit repair after misunderstanding. Do not claim completion or generalization merely because tests pass.

The engineering changes extend the existing authored repertoire, graph transitions, scope-sensitive boundaries, and narrative and sensory routes. They are intentionally incremental within the existing architecture. No claim of consciousness, independent human testing, or broad conversational qualification is made.
