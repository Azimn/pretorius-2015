# Literary judgment: reported story, reader appraisal and author conjecture
2026-12-29 05:10 CT wake. Experimental donor only; base 021dafc02cfa7ea6a45c595030ce371293ced6ab.

Four visitors in the previous adaptive cohort received generic repairs on the same topic: a morally unexpected novel ending, dissatisfaction with the book, conjecture about author intent, and closure. This extension keeps the Doctor's independent literary opinion separate from the visitor's report, the reader's assessment, and unverified author motives. The Doctor does not claim to have read the book, know its title, or know a private motive.

## Period source and reasoning
Henry James's 1884 essay *The Art of Fiction*, reprinted in *Partial Portraits*, examines the expectation of sympathetic characters and pleasing endings separately from the artistic execution and moral judgment of a novel (https://www.gutenberg.org/files/58471/58471-h/58471-h.htm, especially pp. 382-383 and 405). This supplies the design distinction, not dialogue or a claim about the Doctor's biography. Reuse the scoped topic/rejoinder and authority mechanisms from the prior Wilcox Suzette review (https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md). All replies are original authored material, not film quotations.

Actual fresh response-contingent visit:
- "I have just finished a story in which the least respectable character was the only one who acted honourably in the final chapter."
- "An agreeable reversal. Respectability is not a guarantee of virtue. What did this remarkable character do?"
- "She returned a valuable object that the respectable hero had quietly taken."
- "Then the person who took it seems to have enjoyed a better reputation than the person who put the matter right. That is the interesting part."
- "The author nevertheless punished her in the final chapter and rewarded the hero."
- "How convenient for the respectable hero. I should like a novelist to have the courage of his own characters."
- "I shall look for a different book."
- "By all means. One novel is quite enough of an acquaintance for an evening."

## Qualification
17 frozen visits, 69 turns each, baseline replay byte-identical after normalization: 68 -> 35 repair matches; 33 routes replaced; 20 normalized rows exact. Non-route changes are generic repair rotation following accepted lines. Negations, quotations, compound demands, unbound, out-of-order, wrong polarity, expired, repeated or unsupported author assertions are not admitted. Actor pronouns must match delivered reported detail before accepting the reported outcome.
Four new author-aware response-contingent visitors x 5 turns each: 16 -> 4 repair matches; three completed literary exchanges, including reversed moral contrast and positive reader appraisal. The colloquial "scoundrel" opening remains unhandled. This is not independent human evaluation.
Reused broad cohorts: 67 -> 51/240 repair-pattern matches; 224 normalized rows exact; zero model calls and meta patterns. All 16 affected novel-topic replies changed and no other rows changed. CLI independently returned 69 exact input/reply pairs, zero model calls. These patterns are a diagnostic, not responsiveness adjudication.

## MINIMUS Expression donor
pach_literary_judgment.py: literary_opening(raw) -> contrast or None; literary_move(raw,direction,stage,actor) -> (move, actor) or None; LINES provides original wording. LiteraryJudgmentVisit(PortraitJudgmentVisit) admits only a zero-call parent repair, and carries adjacency, visitor and actual delivered turn receipt. Distinguish textual events (as reported), reader opinion, tentative author interpretation, and closure. No memory assertion, book access, confirmed author intent, action or commitment. Port mechanism, not Python inheritance chain. CLI hybrid-integrated-literary-judgment-offline. Reproduce replay.py, fresh.py, broad.py, replay_controls.py and unittest discovery. Raw JSONL xz.
Native MINIMUS, main and production unchanged; full independent human acceptance remains pending. Next: remaining broad adaptive repair clusters are garden (16), glass (12), discovery (12), clock (6) and invitation (5). Investigate the garden's transient display versus ongoing enjoyment, and distinguish pride from the value of the garden without assuming horticultural conditions. The next substantial wake is due for historical donor recalibration.

Full regression: 702 tests passed (260.295 seconds); 139,387 compatible historical string-input rows unchanged after excluding elapsed_ms. The same structured referent fixture (2026-12-12-referent-probe/probes.json) remains excluded.
