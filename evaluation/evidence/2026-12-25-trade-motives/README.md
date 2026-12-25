# Additional trade and hobby motives, 2026-12-25

Parent 514c7e5e9ffe93fa0756dcb584c5312d5aeaef2e. Isolated Expression
donor only. Before candidate authoring, four frozen interactive visitors
introduced bookbinding, optician work, gardening and binding books as a
hobby. The actual delivered question was apt, but its answer could not be
consumed. The existing QuestionReturn slots covered only printers and
painters. Instead of another dialogue framework, reuse QuestionSlot and
MissedAnswerVisit unchanged; extend the slot specifications only after the
actual habit reply, matching its exact utterance, topic and provenance.
Bookbinding trade and hobby are distinct openings, answer categories can
be shared intentionally. No durable beliefs or biographical facts.

Source and license review: revisited Bruce/Sue Wilcox, Writing a Chatbot,
2013, pinned ChatScript commit 8ff9006b5ddee13a067a39285ba50744f6ba7089,
WIKI/PAPERS/Writing-a-Chatbot.md blob
4441a3c1a0783a9e17717a02f3acef8f3456e2b5, license.txt blob
ef89406431a38c5e75a972fa230d07ebefb020ea, MIT. Specific scoped rejoinders
before generic responders, topic-bound rather than globally triggered
answers. No donor text copied. Previous ALICE/ChatScript atlas remains
unchanged. Actual period sources:
- Douglas Cockerell, Bookbinding, and the Care of Books, 1901, library
  bindings pp173-175; structurally sound sections, sewing and attachment to
  boards before decorative finish.
  https://www.gutenberg.org/files/26672/26672-h/26672-h.htm
- Edward Hazen, Popular Technology, 1840, vol 2, Optician and glass grinding
  sections. Opticians make instruments, correction of focus involves lens
  geometry, and glass grinding is a distinct skilled operation. Original
  dialogue draws on this without asserting the Doctor is an optician.
  https://www.gutenberg.org/files/40101/40101-h/40101-h.htm
- L. H. Bailey, Manual of Gardening, 2nd edition, propagating by cuttings,
  ebook lines 967-971: cuttings used to increase particular varieties.
  https://www.gutenberg.org/cache/epub/9550/pg9550-images.html
These are period knowledge sources, not canon dialogue or proof of lived
history.

Actual paired CLI: 25 cases, 57 turns per arm. 13 admitted answers and
two explicit missed-answer repairs; 41 turns exact, one later generic
repair variant following a consumed repair. Wrong subjects, quotation,
negation, third-party, compound, hypothetical and interruption controls
not misadmitted. Twelve binding mutations rejected across first answer,
repair and reopened answer. Four adaptive visitor runs: generic repairs
11/21 turns before, 4/17 after, because paths change. Each new visitor
answer was understood; each reciprocal question still fails. These are
author-aware tuned trials, not independent human acceptance. Historical
replay 2234/2234 exact normalized CLI turns, one non-CLI fixture excluded.
317 full unit tests passed. Frozen cases and policies verified. No model
calls, no main merge, no native MINIMUS integration or film fidelity
qualification. Next fix the actual four reciprocal questions before
expanding further occupations.

Reuse: import TradeMotiveVisit from pach_trade_motives, instantiate
(Individual(), visitor_id), call turn(text) for (reply, trace). CLI mode
hybrid-integrated-trade-motives-offline. From repo root run
python evaluation/pach_visit.py --mode hybrid-integrated-trade-motives-offline
--cases <cases.json> --output <new.jsonl>.
Replay historical fixtures via replay_controls.py, adaptive.py with mode
arguments. Raw JSONL shards and test log retained.
