# Comparison questions and conversational release, 2026-12-29 03:10 CT wake

Experimental donor only, baseline 74ad07f853dfe86561afe42e919f24e1de557a43. The preceding sensory comparison mechanism handled explicit uncertain reports but missed ordinary direct questions and continued interrogating a visitor who had expressly elected to stop. Four actual broad adaptive turns contained the latter failure. This change reuses its existing three-domain control/result lifecycle, allows narrowly scoped question paraphrases, and binds one adjacent release to a delivered result or preference. No new knowledge claim, physical action, commitment, measurement or cause is authorized. No production or native MINIMUS changes.

## Actual dialogue

Visitor: Could the material of the cup change how the tea tastes?
Doctor: Before we credit the cup, did both cups have tea from the same pot?
Visitor: The tea came from the same pot. Both cups were clean.
Doctor: That helps. Was the tea at the same temperature when you tasted it?
Visitor: The thicker cup seemed to keep the tea warm longer. I did not measure it.
Doctor: Then warmth is a possibility, not a measurement. Compare the two at the same temperature before blaming the china.
Visitor: I would rather simply enjoy my tea.
Doctor: By all means. There is no obligation to turn one's tea into a scientific inquiry.

The comparison question is exploratory, not a categorical answer. Its response seeks evidence rather than asserting it. This is a bounded contextual improvement, not independent evidence of voice fidelity or general question comprehension.

## Reuse for MINIMUS Expression

pach_comparison_conversation.py : question_domain(raw) -> domain or None;
closure_line(raw, domain) -> authored line or None;
ComparisonConversationVisit(SensoryComparisonVisit) -> opt-in runtime.
Question entry delegates to existing comparison receipt; release binds visitor, previous actual input/reply and adjacent turn and expires if interrupted. Only zero-call parent repair may be replaced; other substantive routes remain authoritative. CLI mode hybrid-integrated-comparison-conversation-offline. Port the bounded parsing, domain compatibility, report/result distinction and receipt checks, not the Python inheritance chain. Native port and integration remain unqualified.

## Evidence

13 matched author-aware frozen visits, 41 turns per arm: repair pattern counts 34 -> 9; 25 route changes from repair, 14 exact normalized rows. Two other generic rotation differences follow prior successful repair replacement (premature closure and repeated closure remain refused).
Fresh response-contingent four visitors x five turns per arm, 16 -> 4 repair patterns; three complete sequences, fourth indirect breakfast question still unsupported. Author-aware, not blinded or independent qualification.
Old broad adaptive two cohorts, 240 turns each: 87 -> 83 repairs, 228 exact normalized rows, zero model calls, zero meta patterns. Four tea closure repairs replaced, but broad residual failures include literary and portrait judgments and scientific testimony. This is not a human responsiveness rating.
Donor context: earlier cycle reviewed John Stuart Mill's method of difference (https://www.gutenberg.org/files/26495/26495-h/26495-h.html) and Wilcox Suzette's topic/rejoinder approach (https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md). Here the existing controlled comparison is retained while respecting the visitor's topic closure. No imported dialogue or unsupported claims about the film.
Reproduce with python test_pach_comparison_conversation.py via unittest; run replay.py, fresh.py, broad.py, replay_controls.py, and python -m unittest discover. Raw traces compressed with xz. No promotion until independent adaptive and human voice gates.

Next: address the independently recurring reported portrait discrepancy (visitor says subject protests age, distinguishes flattering depiction from good painting). Explore a compositional report/interpretation/esthetic judgment path rather than a global keyword match.

Full regression: 696 tests passed (227.929 s, unittest discovery);
139,296 compatible historical string-input rows exactly unchanged after excluding elapsed_ms. One structured referent fixture (2026-12-12-referent-probe/probes.json) excluded, as before. CLI independently produced all 41 expected input/reply pairs with zero model calls.
