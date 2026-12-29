# Social valuation after conversational repair
Dec 29, noon CT Expression donor cycle. Exact baseline f5ffdfb98a1f65669791ad925a1f4a73d6b0be72; prior archive verified 1,138 manifest entries. Isolated opt-in mode only.

## Defect and donor
Last cycle repaired the Doctor's mistaken interrogation but the next volunteered social detail went straight back to interrogation. This isn't a new brain organ. McCoy et al., *Prom Week: Designing past the game/story dilemma*, FDG 2013, section 2 (https://www.fdg2013.org/program/papers/paper13_mccoy_etal.pdf), separates exchange intent, context-sensitive effects and their authored performance realization. The useful transfer is context-conditioned expression, not affinity scores or global relationship mutation. Emily Post, *Etiquette* (1922), ch VII, reciprocity (https://www.gutenberg.org/files/14314/14314-h/14314-h.htm), supplies a period check on monopolizing conversational turns. Reviewed the existing project's performance and fidelity guides on the handoff branch; the lines here are original authored speech, not film text and not verification of film fidelity.

A visitor's correction of conversation purpose is a temporary context; it is not a preference for all future conversations. One immediately adjacent lossless, whole-turn self-appraisal is eligible only when the previous disclosure and correction are both actually recorded for the visitor, the retained route is a disclosure correction (not a rejection of advice), and the existing runtime had no substantive fit. Seven semantic categories and original responses distinguish enjoyment, interest, amusement, tedium, disappointment, relief and surprise. No guessed named object, relationship change, visitor memory, observed event or physical action. In particular, the next reply clears the parent's staged interrogation receipt because the question was not spoken. The resulting utterance is not proof of what the visitor referred to; these are deliberately subject-neutral comments on their expressed appraisal. Questions, unrelated/new referents, other people's appraisals, quotes, conditional, mixed clauses and explicit negation outside the admitted grammar remain in the control path.

## Actual matched evidence
Frozen 18 visits / 61 matched turns: generic repairs 35→28, exactly seven changed utterances and no other changes in spoken text; zero model calls and zero meta matches. All 61 candidate CLI input/reply pairs agree. Example:

Visitor: My cousin brought over a bundle of letters.
Doctor: Which part do you want my opinion on?
Visitor: I was only telling you about it.
Doctor: Quite. I have mistaken a conversation for an examination. You needn't put it in the form of a question.
Visitor: I found it rather tedious.
Baseline: What is it you want to find out?
Candidate: A very long hour can occupy precisely sixty minutes. One needn't pretend otherwise.

Five pre-frozen, author-aware response-contingent visitor cards, 25 turns per arm, repairs 15→11. Four new appraisals get an original contextual utterance (agreeable, disappointing, amusing, dull); third-person report remains a miss. All four newly successful paths relapse on a further ordinary volunteered detail. Thus this meets the bounded transfer target, not a sustained-conversation claim. A generic aphorism may be a partial answer; independent ratings remain absent. Earlier adaptive cohorts: 240/240 rows unchanged, zero repairs both; no generalization claim. Six alternating trials, ten repeats each of 61 turns per arm, process CPU medians 1,445.5 versus 1,407.7 microseconds/turn on the current host, concurrent regression workload; too noisy for a speedup claim and not a Pentium III measurement.

Previous Windows CI fix independently confirmed: run 52573126014 Ubuntu job 162670152015 and Windows job 162670152671 success. Other three workflows on f5ffdfb9 also succeeded. That qualifies old fixture decoding on Windows, not this new mode or MINIMUS release.

## Donor interface and next
`pach_social_valuation.py` exports `valuation_response(raw)` and `SocialValuationVisit`, opt-in `hybrid-integrated-social-valuation-offline`. Native Expression port can reuse one visitor-authenticated delivered prior pair, original disclosure pair, one scoped expiry, explicit valence admission and selected original line. Retain previous controls and raw transcripts. No model needed. No external action, no relationship write. This is neither a general-purpose semantic classifier nor an independent human quality result. The next worthwhile donor change should address broader topic-continuation from an established subject, not continue adding one more narrowly scoped sentiment line each hour; full human gate and actual MINIMUS integration remain pending.

Reproduce: from this directory verify FIXTURE.sha256; python run.py baseline/candidate (separately), python fresh.py, python broad.py, python replay_controls.py, python benchmark.py; from repo root python -m unittest discover -q; python evaluation/pach_visit.py --mode hybrid-integrated-social-valuation-offline --cases evaluation/evidence/2026-12-29-social-valuation/cases.json --output /tmp/social.jsonl. No native runtime or film playback verified.

## Regression receipt
Full unittest discovery: 724 tests passed in 199.666 s. Historical compatible string-input controls: 139,732 paired turns, zero changed output or trace (excluding the elapsed timing field); one incompatible fixture schema skipped and explicitly identified in `historical-controls.json`. These are deterministic regression controls, not independent human judgments.
