# Preference intent grammar, 2026-12-26

Parent 4dfb3ae724f88d6be66af55c67be0e0c561c370b. Opt-in mode
hybrid-integrated-preference-phrasing-offline, pach_preference_phrasing.py.
Generalizes existing eight-domain authored preference retrieval into three
explicit intent forms (favorite, appeals/favour, named dislike) using a
restricted subject registry, not a topic-by-topic answer expansion.
Positive responses open exactly the existing one-turn reason/dislike slot;
negative responses deliberately do not open a positive reason.
Single unquoted question, exact repair and zero calls required. No new
authored biography, factual authority, corpus, or commitments; same
preference_bank.json blob 9fe30dee6e78877be8f6ae6d3b95bbc3b8ac3318,
with per-entry attribution. The preceding review of PARRY, ChatScript,
Wilcox and ALICE motivates the context-bound grammar, no imported text.

Frozen before implementation: 20 synthetic visits / 120 actual CLI turns.
Baseline repairs 71, candidate 32; 39 replacements, 26 direct grammar
and 13 adjacent reason routes. 48 habit and one authored route retained.
Negatives include quoted/compound/unknown/negated/wrong actor and stale
context. An interruption and second why are not admitted as followups.
Post-build author-aware transfer: three visits / 18 turns, repairs 14 -> 2,
12 replacements. Remaining repairs are an unregistered city request and
ambiguous why after dislike (no supported negative rationale).
All 347 tests passed; 4,245 historical CLI turns unchanged (excluding
elapsed time/mode, one non-CLI referent fixture skipped). Both modes
made zero model calls in new comparisons; summed reported elapsed_ms
5.34 versus 5.33 on frozen probes, 4.70 versus 4.11 on transfer;
not a reliable performance improvement measurement. Raw JSONL chunks
concatenate in numbered order; actual inputs and replies preserved.
Synthetic matched probes, not independent adaptive 120-turn acceptance
or film fidelity. Native MINIMUS integration untested; main untouched.
Interface PreferencePhrasingVisit(Individual(), visitor).turn(text)
returns (reply, trace), with bank subject/kind/origin and exact history
binding. Next conduct diverse adaptive encounters beyond preferences,
rather than more narrow surface-form tuning.
