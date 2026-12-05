# Practical conversation candidate

This opt-in native ChatScript batch is based on review commit
`db3a9f7f90cf03cd80366b4c6821f26fb2ccb0eb`. Enable it with
`--practical-dialogue` in `evaluation/authored_interview.py`.
The general-layer import and the scene controller are preserved. No Python
response generator, model, or cognitive architecture has been added.

The original farewell pattern allowed words scattered through an input to
resemble a departure. The candidate uses bounded phrases. Promises no longer
imply that the visitor has agreed to keep their hands off the apparatus.
Material damage, refreshment requests and offers, borrowing, returning things,
personal disclosures, and short arts and ideas conversations have native rules
and contextual rejoinders. Plain assent and direct answers are deliberate.

Object, loan, visitor relation and repair context expire after four further
volleys. Explicit object corrections invalidate lending permission. A named
visitor relation is never turned into a personal acquaintance of Pretorius.
An unsupported pronoun gets a clarification. This is a small authored vocabulary
with bounded context, not general reference resolution. It does not resolve
multiple people, arbitrary names, quoted speech, or all negation scopes.

The lendable ladder and umbrella, table jug, reading and artistic preferences
are original fictional extensions for this conversational candidate. They are
not asserted as facts from the 1935 film or the historical biography. Existing
scene anecdotes retain their existing provenance. No film lines were copied.

`evaluation/practical_cases.json` contains 55 development turns, including known
failures and contrast cases. It was visible during authoring and is not a
held-out evaluation. Assertions test a limited set of observable distinctions;
they do not establish naturalness or fidelity. Read the complete transcripts.

Run the pinned source-built engine, then the comparison:

```sh
make -C upstream-chatscript/SRC server -j2
python evaluation/practical_review.py --chatscript upstream-chatscript --engine upstream-chatscript/BINARIES/ChatScript --output practical-results --compare
```

ChatScript source pin: `8ff9006b5ddee13a067a39285ba50744f6ba7089`.
The workflow publishes compiler output, full matched transcripts, final-rule
receipts and a summary. Rule receipts identify the last response in a volley,
not necessarily every response. Post-fallback totals explicitly include the
runner's 43 existing smoke turns. Targeted responses can still be wrong.

The external 48-input suite must be opened only after candidate source hashes
are frozen. Changes made after those results are seen need a new independent
evaluation. Results are recorded separately from development acceptance.

Local intake used GitHub's connected file API because this Windows shell could
not resolve GitHub. Its local initial commit is a selected-file snapshot, not
the remote commit. Remote changes, if published, must be parented to the exact
review commit above rather than to that local snapshot.
