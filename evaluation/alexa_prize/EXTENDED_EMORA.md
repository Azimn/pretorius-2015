# Extended Emora experiment

The prior recovery PR #15 passed seven workflows; upstream Emora 46/46 tests on run 48100291118. This experiment builds a stateful graph in the real pinned Emora STDM engine using 11 existing opinion cards, their authored rejoinders and related-topic links, and four public recollection cards. It preserves disclosure limits: gate-zero public cards only; quoted, compound and identity-sensitive inputs abstain. It uses the native authored tea and departure responses, an existing release line, and a short experimental resumption line. No third-party source is vendored and no production route is modified.

Graph state tracks whether a reason and counterargument have already been offered. An interruption suspends the precise phase; a resumption returns to it. Explicit subject changes and release abandon the old activity. Unrecognized inputs abstain instead of simulating comprehension. The graph is deliberately scoped to these public topics and is not a complete replacement.

Run with pinned upstream installed (see recovery workflow): python evaluation/alexa_prize/extended_replay.py emora-extended.json

The five authored diagnostic visits are designed alongside this implementation, not held-out. Both builds receive the same input sequence, but the native baseline can choose other legitimate responses. Exact authored-target matches measure access to selected content, not overall relevance or human believability. Route labels differ across implementations. Candidate abstention is not success except on intentionally negative diagnostic turns. The default remains unchanged pending fresh adaptive evaluation, licensing review, and broader coverage. Record actual CI outputs before any promotion.
