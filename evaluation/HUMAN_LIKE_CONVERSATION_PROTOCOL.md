# Conversational believability acceptance protocol

Status: proposed engineering gates, not a finding that the system is human-like.
The character remains fully offline, symbolic, non-LLM at runtime.

## Evidence levels

A. Automated functional checks: deterministic behavior, route correctness,
context expiry, trust, privacy, history, zero runtime LLM calls. These establish
correctness only.

B. Fixed development conversation: actual runtime transcript with known inputs.
Useful for regression; not evidence of generalization.

C. Fresh simulated conversation: a new visitor without prior exposure to the
current recognition bank where possible, choosing subsequent remarks from the
actual public replies. Freeze inputs/transcript before tuning. Report evaluator
identity and limitations. A response-conditioned authored policy is weaker
than an open-ended human visitor.

D. Blinded human interaction: unfamiliar participants interact with the candidate
and comparable controls without being told which is which. Obtain informed
consent for recording, allow withdrawal, use fictional role-play with no
requirement to disclose private details. Reveal system identities afterwards.
No deceptive impersonation of actual people. Keep separate conditions for
natural conversation and character fidelity.

## Per-turn annotation (all turns, not just failures)

* Relevance: 0 unrelated/repair, 1 partially responsive, 2 fully responsive.
* Grounding: 0 contradicts or invents a consequential premise, 1 uncertain or
  imprecise, 2 correctly tracks meaning and referents. N/A only where genuinely
  not applicable.
* Continuity: 0 lost/incorrect context, 1 partial, 2 coherent; N/A when no
  prior context is required.
* Conversational contribution: 0 obstructive/stock, 1 appropriate response,
  2 apt new material, reciprocal question or natural transition. A question
  is not automatically a contribution.
* Voice: 0 inconsistent, 1 plausible but generic, 2 recognizably Pretorius.
* Natural phrasing: 0 unnatural, 1 stilted, 2 natural in the period context.
* Repair flag: actual generic repair separately from relevance.
* Notes: quote the smallest necessary excerpt, identify concrete issue,
  and distinguish author judgment from measured runtime trace.

## Proposed release gates

On fresh conversation: >=85% fully responsive turns; <10% generic repairs;
>=85% correctly grounded/context-dependent turns (state denominator);
no repair streak longer than 2; no sustained repetitive interview loop.
These provisional thresholds are engineering targets, not established
scientific norms. Do not use a single combined score to hide failure.

For stronger evidence, recruit at least 10 consenting unfamiliar adult
visitors for an exploratory pilot, counterbalance candidate/control order,
aim 20-30 minutes per session, obtain independent blinded ratings.
Controls: the frozen earlier rule-based implementation and a human
role-playing Pretorius under the same constraints. Use human-written
dialogues only as a separate transcript-rating comparison, not as an
interactive human control. Measure enjoyment, naturalness, perceived
individuality, and desire to continue on a four-point anchored scale.
Aim for median >=3/4 for naturalness and recognizable character, report
distributions and exact n; do not claim equivalence from non-significance.
Use two raters for transcript annotation where possible, report disagreement.
This is exploratory evidence, not proof of human indistinguishability.

## Frozen fresh visit, December 7

test_fresh_conversation_20261207.py was committed before subsequent
adjustments. It makes a continuous 60+ turn visit, including response-based
followups, and replays the same visitor inputs against ConversationAccessVisit.
CI logs include the actual replies, routing, input digest, repair counts,
repetition, and zero-call check. The visitor policy is authored and bounded;
not an independent participant. Do not tune to its examples before recording
the first result. Any later training exposure turns this into a regression set.

## Known qualitative defects from actual prior transcripts

At aff4f4bf the 377-test suite passed and the 12 recollection chains ran.
Observed: "It is quite interesting." received a reply about difficulty.
A ghost anecdote volunteered a supper but did not introduce the widow before
the visitor was scripted to ask about her. The learning opening presupposed
a difficulty the visitor had not mentioned; accomplishment assumed a
difficulty or satisfaction. Meaning-sensitive reactions and neutral openings
address these known development failures. The widow is now introduced using
the existing public archive opening. Qualification of the changes is pending.
The recollection transcripts were authored cases, not a human trial.

Record actual commit, CI run, visitor selection method, every transcript,
scoring notes and limitations for each new evaluation. Never relabel a repair
as responsive or count an authored example as runtime evidence.
