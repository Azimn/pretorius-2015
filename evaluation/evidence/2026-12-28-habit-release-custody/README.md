# Pretorius Expression: social release custody (2026-12-28 18:10 CT wake)

Parent: d774f0e01dcb5e4d48838fb43996a3633e32b8d2 (verified branch tip before editing).
Opt-in mode: `hybrid-integrated-habit-release-custody-offline`.

## Failure and implementation

The criteria-first inquiry test lost four existing trajectories because the visitor's direct topic change was answered correctly by the social habits layer. That successful reply never created the formal inquiry release receipt. The next return to the named testimony therefore fell into generic repair.

`HabitReleaseCustodyVisit` preserves the already delivered public answer exactly. It admits a suspension only when the existing complete release grammar matches, the preceding actor-local testimony chain validates, and the actual selected zero-call route is exclusively the reviewed social release (no uncovered clauses). It uses the same exact release-chain validation and bounded distinct-topic gap policy. The default parent's reply validator is unchanged in effect, while the opt-in subclass recognizes the two existing authored social-release lines. The trace records custody, not verification, assent, evidence, commitments, opinion or world updates. No new response wording or phrase matcher. No model. No MINIMUS runtime or production mutation.

Example: visitor asks to discuss something else; the existing courteous reply remains "Very well. We needn't speak of it." Later a specific question returns to the independent-observation dispute. Previously generic "Which part do you want my opinion on?" is replaced by a grounded recap of the reported relation and basis. The criteria and verification followups then work separately, without saying anything was proved.

## Reproduction

From project root:
```sh
python evaluation/evidence/2026-12-28-habit-release-custody/freeze.py
P=evaluation/evidence/2026-12-28-habit-release-custody
(cd "$P" && sha256sum -c freeze.sha256)
python "$P/replay.py" before > "$P/before.jsonl"
python "$P/replay.py" candidate > "$P/after.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-habit-release-custody-offline --cases "$P/cases.json" --output "$P/cli.jsonl"
python "$P/adaptive.py"
python "$P/compare.py"
python "$P/replay_controls.py" > "$P/historical.json"
python -m unittest discover
```

53 matched visits, 2,309 turns per arm; 12 release receipts gained without changed speech, 36 generic repairs replaced (12 reentries, 12 criteria, 12 verification); 2,261 rows exactly unchanged. All 29 available negative visits unchanged. All 2,309 CLI outputs match direct API; zero model calls in both arms. Six response-contingent author-aware visits completed the return/criteria/verification chain compared with zero baseline. Exact actor, history, pair and gap mutation controls reject recall. Initial development test incorrectly assumed one intervening opinion rather than two; fixed test to advance both, focused tests passed. No independent human rating, spontaneous semantic generalization, film viewing/listening or native C99 integration is claimed.

## Donor rationale and provenance

Bruce Wilcox's [Suzette account](https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md), section DESIGN ISSUE: TOPICS, describes retaining previous topics on a stack and separately binding rejoinders to the preceding output. Read the actual published example and transfer the mechanism, not text: releasing a topic should not destroy a legitimate explicit return, but a successful alternative reply must remain authoritative. W. Stanley Jevons, *The Principles of Science*, 1883 edition ([Gutenberg](https://www.gutenberg.org/files/74864/74864-h/74864-h.htm)), period source for keeping independent tests distinct from certainty; the source is not canon or a claim about Pretorius's history. Original authored responses are unchanged. Previous fourth-cycle PARRY/ChatScript/ALICE calibration remains in the parent receipt; no upstream code imported.

Reusable interface for MINIMUS Expression: retain an actor-tagged exact transcript receipt, validated inquiry-chain axes, actual selected release disposition, up to eight turns of admissible intervening opinion receipts; a named reentry can consume it once. Carry only this bounded state through the equivalent native seam, not Python conversation history wholesale. Do not infer receipt from text alone. Next: qualify an explicit return to the earlier of two separately suspended inquiries or discard this extension if actor-local custody cannot be guaranteed. Preserve ten-organ qualification and independent voice gate.

Full clean regression after the fixture correction: 665 tests passed in 92.015 s. Initial retry log was shared by two concurrent runners, so only the final isolated full-test log is used as the qualification receipt.

Historical replay: 125,953 matched rows; 125,687 exact. Changes confined to four prior testimony/criteria fixture groups: 98 metadata-only social releases, 104 generic repairs replaced by explicit reentry/criteria/status, 64 changed generic repair phrasings after earlier improvements. Audit reran every affected visit and confirmed quoted and conditional status queries remained generic repairs, with no evidential or world-state upgrade. One earlier non-dictionary referent fixture was not compatible with this replay. No changed successful spoken line. Full raw historical change audit and metrics attached.
