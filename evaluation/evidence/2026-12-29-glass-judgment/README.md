# Glass judgment: an observation is not its explanation
2026-12-29 07:10 CT scheduled wake. Exact base e0bc2d1635c526e57d257e5d622d6b64a5ff62d1. Opt-in development only.

Three broad adaptive visitors received repairs throughout reported glass-plate conversations. The new donor makes a distinction between appearance, cause, evidence, comparative tests and the visitor's uncertainty. It retains the Doctor's own skeptical opinions without being needlessly hostile or becoming the visitor's assistant.

## Sources and transfer
- John Tyndall, *The Forms of Water in Clouds and Rivers, Ice and Glaciers*, §1 para.12 (p.5); §63 para.444 (p.175), preface dated April 1874, https://www.gutenberg.org/cache/epub/63803/pg63803-images.html. Tyndall describes the condensation of atmospheric moisture on cold glass and the distinct possibility of competing causes in a scientific dispute. Transfer: offer condensation as one possible explanation, identify surface/temperature conditions, ask whether a comparison was made, and suspend judgment if there is insufficient evidence. No claim that the Doctor read this book, knows the colleague's theory or witnessed the event. Original authored lines, not copied dialogue.
- Richard Wallace, AIML 2.0 draft, https://github.com/drwallace/AIML-Spec/blob/master/aiml.md, sections on matching the prior output, topic and input, including examples around lines 770-814 and 883-906 in the retrieved rendering. Transfer: one specific follow-up state bound to the content of the previous actual turn and visitor, rather than a global keyword match or an inferred agreement. Revisit of primary design and example, not engine execution or imported dialogue/code. PARRY/ChatScript/ALICE license and example recalibration was completed in the immediately preceding garden cycle.

## Results
Frozen 14 visits, 47 turns, baseline reproduced byte-for-byte. Generic-repair regex 46 -> 21, 25 route changes and 10 exact normalized rows. Of the remaining non-route changes, repair rotation differs after a successful replacement. Three focused unit tests verify routing, actor agreement, prior-output receipt, refusal to cross-bind a mismatched phrase, scope expiry, unknown chemistry, compound/quoted/negated inputs, and no inferred execution. Wrong-pronoun closure is intentionally refused. Four author-aware, response-contingent adaptive visitors x5 turns: 16 -> 6 repair matches; the colloquial fogged-slide opening remains missed, and two wrong-pronoun closings remain repairs. In broad reused cohorts, 35 -> 23/240 repairs; 224/240 normalized exact, all 12 glass-topic repairs removed, four discovery-topic rows changed due to downstream repair rotation and visitor choices, still repairs. Zero inference calls or meta patterns. 47 actual CLI input/reply pairs exactly matched direct runner with zero calls. These are targeted transfer and regression measures, not independent ratings of naturalness, voice or full responsiveness.

Actual response-contingent excerpt:
- Visitor: A colleague tells me that a spot appeared on a glass plate only after he breathed upon it. He insists that proves his theory.
- Doctor: A spot on glass is hardly a certificate of truth. Moisture from the breath may condense there. What was the plate like beforehand?
- Visitor: The plate was clear beforehand. The spot appeared within a few seconds.
- Doctor: Then you have an account of when the spot appeared. You have not yet disposed of the temperature or the condition of the surface. Was another plate tried?
- Visitor: The observation seems real enough. I don't know what it proves.
- Doctor: Quite a proper distinction. The spot may be genuine and the explanation quite fanciful. I should want a comparison before awarding anyone a discovery.
- Visitor: I'll suggest that he separate the result from his explanation.
- Doctor: Precisely. Let the spot retain its modest dimensions; it need not carry an entire theory upon its shoulders.

## MINIMUS Expression handoff
pach_glass_judgment.py: glass_opening(raw) returns reported colleague pronoun or None; glass_move(raw,stage,actor) returns a bounded move or None. LINES holds seven original utterances. Runtime GlassJudgmentVisit(GardenJudgmentVisit) permits zero-call parent repairs only, same visitor, an adjacent actual output receipt and internally consistent pronouns, and drops state on unrecognized moves or explicit closure. For native integration use one compact per-actor topic slot with stage/source/receipt instead of copying Python inheritance. No external perception, verified fact, inferred cause, actual experiment, commitment or physical action. This is a reported scientific conversation, not a scientific experiment. CLI hybrid-integrated-glass-judgment-offline. Reproduce replay.py, fresh.py, broad.py, replay_controls.py, unittest discovery, and the actual CLI with cases.json. No production, main, native MINIMUS, film-viewing or human evaluation qualification.

Next: remaining broad repairs discovery (12), clock (6), invitation (5). Prioritize actual discovery/motive/evidence turns; avoid converting motives into evidence against a result.

Full final regression: 708 tests passed in 154.274 seconds. Historical comparison: 139,501 compatible string-input turns, zero changed normalized rows; previously excluded structured referent fixture remains excluded. No candidate source changes after final regression began.
