# Report revision after a delivered source or evidential threshold
2026-12-28, 08:10 Central scheduled wake. Isolated donor branch only.
Parent c3b7bcffff22f80c30f65f0d8486fe9e390d754b; exact recovered source manifest verified (668 blobs). 

## Defect and executable transfer

A visitor can correct testimony after the doctor has provisionally evaluated it,
explained where the assertion came from, or specified the evidence required.
The prior runtime produces generic repair on the correction, the ensuing
assessment question and the source question. The new mode
`hybrid-integrated-report-revision-offline` takes an explicitly scoped correction
of the already bound report and evaluates the replacement, not the stale report.

`pach_report_revision.ReportRevisionVisit.turn(text)` extends the prior opt-in
mode. The receipt must match the actor, exact delivered history pair, previous
source/closure/assessment chain and the immediately preceding turn. The
threshold anchor is checked against the original criterion selection. A report
change consumes the receipt. The new assessment and source status each require
the immediately delivered, independently revalidated corrected receipt.
Prior report text/kind/turn and correction turn are kept in trace. The replacement
is still visitor testimony. No claim is marked verified, no durable opinion,
world state, agreement, commitment, or question resolution is inferred.
No model calls. Explicit `Correction: <single same-topic finding>` is the only
new admission syntax. A same-kind report, unrelated claim, multiple sentences,
unbound bare report, stale report, altered receipt or different actor do not
authorize a replacement. Other phrases retain prior behavior.

## Evidence

Preimplementation fixture frozen by `freeze.py` and `freeze.sha256`. 504 cases:
108 positive (six topics, three prior finding kinds, two alternative kinds, three
delivery stages); 324 matched controls, 54 intervening turns, 18 fresh visits.
Actual matched runtime: 9,378 turns; 9,054 entire rows unchanged, 324 generic
repairs replaced (108 each correction, assessment, source). Candidate CLI
produced identical replies on all 9,378 turns. Generic repairs 1,872 to 1,548.
All new routes preserve false verification, action, commitment and assent flags.
Examples from actual trace:

Visitor: Correction: He interpreted the deflection as a fault in the needle.
Before: Which part do you want my opinion on?
After: Very well. That is a correction to your account. A defect in the needle
would be an entirely different interpretation. I should want the date and the
writer before drawing a conclusion.
Visitor: Does that alter your opinion?
After: It would weaken that interpretation of the observation, not settle who
deserves the credit. I should reserve final judgment until the report is substantiated.

Unretuned transfer: 6/18 positive corrections reached versus 0/18 baseline; both
reject 12/12 negative prefixes. The supported prefix with a different source
question transfers; the two alternate natural correction prefixes do NOT.
This is a bounded donor mechanism, not general conversation quality.

635 unit tests pass, including tampered actor/source/closure/anchor/correction/
assessment and consumed receipt checks. Raw transcript archive is split into
ordered parts: `cat transcripts.zip.part-* > transcripts.zip`, then unzip and
`sha256sum -c raw.sha256`. Reproduce `python replay.py baseline`, `python replay.py
candidate`, and `python ../../pach_visit.py --mode hybrid-integrated-report-revision-offline
--cases cases.json --output cli.jsonl` from this evidence directory, using a fresh
file for CLI output. Full regression is run from repository root using
`python -m unittest discover`.

## Research applied

PARRY/DOCTOR RFC439 (1973), https://www.rfc-editor.org/info/rfc439/ : repeated
unproductive requests and ignored topic transitions demonstrate why stateful
uptake matters. This is a dialog behavior reference, not a psychiatric template.
John Stuart Mill, A System of Logic, 1843, Book V, available 7th edition volume II
at https://www.gutenberg.org/files/35421/35421-h/35421-h.htm : distinguish what
was observed from the inference expressed in an account. Operational transfer:
re-evaluation of changed testimony with explicit source flags, not silently
converting the new claim into observation. No imported dialogue or film text.
The previous fourth-cycle review remains current; no new film playback claimed.

## MINIMUS handoff

Portable interface: actor-local delivered receipt chain, old and replacement
statement/kind, correction turn, one-use assessment/source eligibility, all
authority flags false. Native Expression can implement these semantics without
Python or an LLM, but must test actor separation and receipt integrity against its
own event store. No native MINIMUS integration, production change, merge, held-out
live human quality or film fidelity qualification occurred. Next: test competing
same-topic reports and explicit referents without relying merely on a prefix.

Historical replay: 67,207 previous turn/reply/trace rows unchanged exactly
(excluding elapsed milliseconds); one pre-existing non-dictionary probe
file skipped, identified in historical.json. No new difference outside the
predeclared correction tracks.
