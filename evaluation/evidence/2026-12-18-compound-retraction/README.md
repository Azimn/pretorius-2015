# Do not confirm a visitor's retracted location

Pretorius 2015 research donor for MINIMUS Expression. The campaign head
checked for this wake was The-Doctor-Lives `6cf3778903bcda29e2a05acb77a1675d27543a6e`.
The local dialogue checkout was `ab1cd182be8457db937e82df0d6553b2535bbf80`;
the selected donor branch head was `06b2f191c52eb422c7301e528a996ca6bab9dbe1`.
Both have matching blobs for pending_answers.py, test_pending_answers.py,
evaluation/authored_interview.py, and the two native scene source files.

## Measured

- Matched nine-turn actual ChatScript CLI visit per arm, zero LLM calls.
  Base confirmed both a retracted location (turn 2) and an uncertain
  correction (turn 5). The patch produced native abstention for both.
  This is an improvement in factual restraint, not a correct substantive
  answer. Native fallback was generic in both cases.
- Six turns were byte-identical, including clean location plus unrelated
  second observation and clean explicit correction. A chamber-music turn
  had a different native variant; the ordinary topic route remained native.
- 69 unit tests passed with the patch. The four added methods contain
  10 subcases; seven assertions fail when these methods are copied into
  the unpatched checkout. These aren't independent human trials.
- Read actual source: PARRY original MLISP ANSWER1 persists LASTTOP and
  QWORD independently; A.L.I.C.E. that.aiml binds short replies to a specific
  previous bot output; ChatScript's HARRY introductions topic and Wilcox's
  Writing a Chatbot and Making It Real show scoped rejoinders. Borrowed
  the scoping principle, not characters, rules or text. ChatScript MIT
  license inspected; no donor code/text from any of those references
  copied. No new film playback or voice fidelity claim.

## Reproduce / transfer

Run `python -m unittest -q` from the root. For each arm, load the visitor
inputs from matched.json and finish with /quit. Run
`python evaluation/authored_interview.py --chatscript /path/to/disposable/engine --scene-batch --interactive --pending-answers --output /path/to/output`.
The cached executable used here has SHA-256
`70cfed469368d842bd46a07ca68272cf59a182e76a0a5a5a1a2ce261eff6ef04`.
Optional strace tracing was unavailable in the sandbox; the same CLI
ran the compiler directly. Run against isolated user stores; do not
expect identical independent native response variants.

MINIMUS seam: apply this guard before an answer candidate can become a
durable delivered-speech event. Only consider it after binding the
current input and exact emitted question to the same authenticated
recipient. An abstention has no memory, amendment, or ACK effect.
The Python donor's PendingAnswers.observe/answer state is session-local,
not a portable memory authority. The C99 port, saved interleaved two-visitor
check, and resolving the final statement rather than falling back are
all still pending. No campaign, default, release or production change.

Publication: the connector rejected the in-place blob update twice despite
matching readback, so this branch carries a portable patch rather than an
already-applied module edit. `git apply --check` and a clean checkout
apply plus all 69 unit tests were verified locally.
