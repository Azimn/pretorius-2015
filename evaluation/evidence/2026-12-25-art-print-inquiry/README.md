# Transfer the inquiry graph to painting and printing (2026-12-25)

Parent a58c1af85ff8ba5ff9e62cb10feadef9d4038bca. Opt-in mode
`hybrid-integrated-art-print-inquiry-offline` in evaluation/pach_visit.py.
No changes to existing modes, MINIMUS or production.

Freeze six adjacent questions after three actually delivered motive_followthrough
nodes. All six originally received generic repair. Reuse the unchanged
pach_bounded_rejoinder.select_edge, with a new graph keyed by subject,
answer_kind and question_kind. Each node has two alternative edges. Do not
infer a subject from a free-standing question. The current prior pair and
visitor/turn count must match, the previous answer must actually have been
delivered by the appropriate route, and only a zero-call repair can be
replaced. Unknown, stale, quoted, compound, statement, wrong-domain and
repeated questions decline the graph. No fact or commitment mutation.

Matched actual CLI: 27 cases, 129 paired turns, 117 replies exact, nine
repairs answered (six distinct questions plus three repeat controls' first
occurrence), three subsequent generic repairs rotate. Twelve binding
mutations tested. On three author-aware adaptive visits, the baseline
returned six generic repairs in 21 turns; candidate returned three in 21.
The new follow-ups remain unanswered: winter light, grey-card comparison,
proof errors. This is not an equal-input comparison of the adaptive
branches, not blind or human evidence, and no assertion of film fidelity.
No LLM calls were made by the new route. 3019 prior actual CLI controls
identical apart from mode/time, one non-CLI fixture excluded. 328 unit tests
passed. Raw transcript shards join in lexical order per prefix.

Period background consulted directly: John Ruskin, The Elements of Drawing
(1857), paragraphs 47-55, 168, https://www.gutenberg.org/files/30325/30325-h/30325-h.htm
(observe reflected colour, not predetermined shade; outline is not a
substitute for observation). A. A. Stewart, Typesetting (1919), pp. 42-44,
https://www.gutenberg.org/files/46113/46113-h/46113-h.htm (spacing judged by
visual uniformity and readability). Lines are original fictional conditional
opinions, not quotations or claims that Pretorius practiced these arts.
Independent mechanism precedent reviewed in parent: Wilcox ChatScript
topic/rejoinder manual, https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Basic-User-Manual.md ;
use contextual edges, not imported dialogue/code.

MINIMUS transfer: consume exactly one current delivered node id scoped to
visitor/session and prior completed sequence; store (subject,motive,kind),
choose a unique whole-input vetted edge only if the existing expression
router returned generic repair and zero external calls. Return wording
only; no action, fact, or goal authority. Invalidate on intervening turn,
scope/revision change, replay or ambiguity. A native C99 caller needs its
own tested edge matcher and exact custody, not an assumption this Python
adapter is installed. Next: evaluate new visitor domain and broad unseen
adaptive visits, not extending every finite graph indefinitely. Human
acceptance and native testing remain outstanding.
