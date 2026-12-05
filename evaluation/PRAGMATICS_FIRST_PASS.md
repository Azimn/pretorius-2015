# Native pragmatics first-pass results

Source: https://github.com/Azimn/pretorius-2015/actions/runs/47498370941 (commit 3cf98ccb069dfea9175eaa2f7de08762c42443ac). Both jobs emitted 91 matched replies (43 standard interview turns plus 48 development probes); no empty replies. Exact stock fallback count: 40 baseline, 18 candidate. This measures coverage, not naturalness. No independent held-out or human test.

Actual examples:
- "Who is Clara?" -> "Clara Weiss. A practical woman. She has very little patience with unnecessary explanations."
- "What is she like?" -> "Practical, and not particularly impressed by my explanations."
- "And the worst?" -> "She has a habit of deciding that I have said quite enough."
- "I nearly fell. May I sit?" -> "Are you hurt? Certainly. Take the chair."
- "Tell me about a professor of yours." -> stock fallback. The interrogative rule missed an imperative.
- After "Let's talk about something else", "And the worst?" still referred to Clara. This is stale thread leakage.
- "I am not tired." -> "Sit down for a little while." Negation missed.
- "I heard you were going to leave." -> "When do you go?" Role confused.
- "I cannot remember." -> "Then I should begin there." Incorrect positive rejoinder.
- All six substantive turns in the engraver scenario still fell back. Open-domain reasoning/dialogue remains weak.

Second pass changes routing for imperative biographical requests, explicit topic release, negated tiredness, reported plans, and negative memory follow-up. New role-and-closure probe is a development case, not independent evaluation. No new cognitive architecture. Film fidelity and independent review remain unverified. The imported general-layer package remains a separate control, not claimed as merged.
