# Portrait judgment: reported complaint, motive and aesthetic opinion
2026-12-29, 04:10 CT scheduled wake. Experimental donor only, baseline 32de8081ccd709483f5845c2681b983a7c04ca96.

The prior adaptive run exposed four visits in which a sitter's objection to looking too old, the visitor's conjecture about flattery, and the visitor's separate artistic appraisal all received generic repairs. The new path distinguishes the report from the visitor's conjecture and distinguishes both from a judgment of the painting. It uses the same bounded report/rejoinder mechanism as earlier scoped exchanges, without inventing a fact about the sitter or asserting the Doctor has seen the picture.

## Source and mechanism
Read Whistler's own published 1890s collection, *The Gentle Art of Making Enemies*, specifically his discussion of aesthetic arrangements and portraiture (https://www.gutenberg.org/files/24650/24650-h/24650-h.htm). It distinguishes the subject's identity from the picture's artistic qualities, and the depiction of a person from superficial reproduction. This inspires the separation of judgments, not a claim that Pretorius read Whistler, nor an import of his dialogue. Reuse the topic/rejoinder mechanism from Bruce Wilcox's Suzette paper reviewed at the 02:10 CT wake (https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md). All lines original and exploratory.

Actual fresh visitor:
- "A portrait of a colleague has been shown. He says the artist has made him look rather too solemn."
- "One complains of the painter when one's quarrel may be with the mirror. Did you think it a good likeness?"
- "The likeness is rather good."
- "Then the painter may have succeeded rather better than the sitter wished."
- "I suppose he wanted a more flattering portrait."
- "Quite possibly. There is a remarkable difference between wishing to be flattered and proving that the painter has been unjust."
- "The painting itself is good."
- "Precisely. I should judge a painting by rather more than the gratification of its subject."

## Results
15 frozen matched visits, 50 turns each: 49 -> 22 repair-pattern matches, 27 new routes, 14 exact normalized rows. Freeze hash and exact baseline replay preserved. Other differences are generic repair rotation following successful replacements. Distinct sitter pronouns and matching referents, quote, negation, compound intent, unbound, repeated and expired controls; no invented evidence or action.
Four author-aware fresh response-contingent visits x 5 turns each: 16 -> 4 repair-pattern matches. Three complete contextual sequences, including a poor picture contrasted with a good likeness and a younger-looking sitter. Fourth ordinary indirect family wording is unsupported. Fresh cases are authored with knowledge of tested mechanism, not blind.
Two reused adaptive cohorts, 240 turns per arm: 83 -> 67 repair matches, 220 exact normalized rows, zero inference calls, zero meta patterns. All 16 portrait repairs replaced by original contextual responses. Four subsequent novel-topic rows change generic repair rotation or adaptive input; neither arm succeeds on these, no new repair count there. CLI independently returned all 50 expected input/reply pairs exactly, zero calls. These are development measures, not full responsiveness or human voice ratings.

## MINIMUS Expression handoff
pach_portrait_judgment.py: opening(raw) -> (sitter pronoun, complaint) or None; portrait_move(raw,sitter,stage) -> move or None; LINES supplies original replies. PortraitJudgmentVisit(ComparisonConversationVisit) wraps only a zero-call parent repair; prior actual delivered actor/turn/input/reply receipt is consumed on the next turn and any substantive route or unrelated input clears it. No model calls, memory assertion, commitment, perception or physical action. Port the bounded parsing and report/conjecture/appraisal distinction rather than the Python inheritance chain. CLI hybrid-integrated-portrait-judgment-offline. Reproduce with replay.py, fresh.py, broad.py, replay_controls.py, unittest discovery. Raw JSONL is compressed with xz. Native integration, independent human voice and full adaptive acceptance gate remain unqualified. Next: broaden reported literary evaluation using the novel-topic residual, distinguishing observed ending, reader's judgment and conjecture about authorial purpose. Do not assume private intent.

Full regression: 699 tests passed in 108.799 seconds; all 139,337 compatible historical string-input rows equal after excluding elapsed_ms. One structured referent fixture (2026-12-12-referent-probe/probes.json) excluded as before.
