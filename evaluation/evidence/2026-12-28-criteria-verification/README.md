# The evidential criterion is not an established result
Dec 28 2026, 5:10 PM CT. Isolated Pretorius 2015 conversational donor for MINIMUS Expression.
Baseline 0304dca67481ad55bb0938b33799443d0047813d, tree e32b518d4aa8cd4ceb76bb14885cc3db8d39e0d1. Recovered exact selected 742-file source archive. Donor reopened testimony 40c3e357ec73cea9950fc8e8a71b8f583b200cbc, reentry 7993030298df4e8a1172af2ea59e1e109937eac0, threshold 5c3794f1a4fcbd317952db49dc21e3c83721cc97 and previous frozen cases 1dd730ee30c3865edff325a05f04552472bfc000 matched live GitHub hashes. Parallel main 853b84dee286e708c7080e04e2ff82b157ed8685 and integration 5a0ada73cb7adb5709e697c33a7f334586f6010c unchanged.

## Recurring donor calibration (reviewed this wake)
- Colby, Weber and Hilf, *Artificial Paranoia*, 1971, pp. 19-20 (https://courses.cs.umbc.edu/undergraduate/471/spring20/02/resources/colby_71.pdf#page=19). Actual printed interview returns to an earlier subject while the modeled response disposition persists; other exchanges show conditional willingness to discuss. Borrow continuity of a stance across conversational moves, not the psychiatric model or its wording. Published article, no code or transcript copied; no donor reproduction claimed.
- Bruce Wilcox, *Suzette: The Most Human Computer* (https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md), topic and rejoinder sections: topic stack permits returning to earlier subjects, nested followups are local to what was said. The basic manual's rule syntax and verification examples (https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Basic-User-Manual.md) distinguish immediate followups and free responders. Reviewed actual published examples; use adjacency and verified prior utterance, without importing script or text. The existing donor archive preserves ChatScript MIT license (research/rule_donors/LICENSE-ChatScript.txt); upstream direct license retrieval failed, so do not assert newest revision checked. Earlier atlas pinned 453fdd238d7d322d67ee2580508b113da364db94.
- AIML Foundation draft AIML 2.0 specification (https://github.com/AIML-Foundation/AIML-2.0-Spec/blob/master/aiml.md), actual example and Graphmaster sections: input, previous bot response and topic are matched jointly. Favor these three conditions rather than global word matching. Specification is not a corpus license. No ALICE text, PARRY source or ChatScript code imported, no native donor execution claimed.
- W. S. Jevons, *The Principles of Science*, 1883 stereotyped edition (https://www.gutenberg.org/files/74864/74864-h/74864-h.htm), preface and chapter on hypothesis, distinguishes expected consequences from checking observations. Thus the Doctor should be able to answer a question about verification after giving his criterion, without granting evidence.
- Character reference: released *Bride of Frankenstein* (1935) sole canon; preserved McClelland cue sheet and TCM seek leads in handoff. No actual film viewing this run. New authored line not a quotation or contemporary fact.

## Observed defect and changed runtime
Previous adaptive visits exposed exact threshold followed by verification failing despite valid reentry. A question about method is not verification. Here the two followups can be asked in either order. CriteriaVerificationVisit is an opt-in subclass of ReopenedTestimonyVisit; records only a verified adjacent criteria response when verification had not been answered, binds actor, earlier release, reentry history, source relation, dispute basis, domain-specific criterion and turn receipt. A direct next verification question can replace only an existing zero-call repair. One-use, clears after an unrelated, duplicate, reported or conditional move; previous verify-then-criteria route unchanged. No semantic expansion, no evidence, world, opinion, assent, test or commitment mutation. No new topic dictionary. This is a bounded compositional fix, not a new cognition organ.

## Executed
72 frozen visits (12 two-topic positive, 60 adversarial controls), 2,262 turns per arm. Full baseline before candidate. Candidate removes 20/24 post-criteria verification repairs, 2,242 exact rows, 20 changed all authorized. Every negative unchanged; API/CLI exact reply parity 2,262. Both arms zero model calls. Example, after explaining a test:
Visitor: Have you established which account is correct?
Before: Which part do you want my opinion on?
After: No. I have told you what I should require, not what I have established.

Four failures were upstream, not new criterion handling: the earlier explicit stop "Let's talk about something else." took the successful habit:release route ("Very well. We needn't speak of it.") rather than testimony_release, so the later named return lacked a valid suspension receipt. Do not override useful spoken habit reply or pretend the prior inquiry was saved. Next precisely test whether this valid host-visible release can carry the same testimony custody, including independent topic pivots, while preserving the habit response; don't add more wording rules. 
Six fresh author-aware response-contingent visits (existing stem, new decision path) show 3/6 candidate verification successes vs 0/6 baseline. Three failures: paraphrased verification, preexisting release custody gap, paraphrased criteria. The subsequent new ordinary music request remained a repair in all three successful candidate visits; repaired clock opinion was handled in every visit in both arms. Broad ordinary coverage and human voice remain open, not cured by this repair.

## Reproduce and handoff to MINIMUS
```sh
D=evaluation/evidence/2026-12-28-criteria-verification
python "$D/freeze.py"
(cd "$D" && sha256sum -c freeze.sha256)
python "$D/replay.py" baseline >"$D/before.jsonl"
python "$D/replay.py" candidate >"$D/after.jsonl"
python -m evaluation.pach_visit --mode hybrid-integrated-criteria-verification-offline --cases "$D/cases.json" --output "$D/cli.jsonl"
python "$D/compare.py"; python "$D/adaptive.py"
python -m unittest discover
python "$D/replay_controls.py"
```

Reconstruct raw transcripts.zip from numbered binary parts and verify raw.sha256. MINIMUS Expression can implement a two-bit per-inquiry followup state (criteria supplied, verification answered) drawn from delivered source receipts, not a new language model or memory claim. Require the same scope and adjacent delivered criteria; an actual observation verified by host remains separate. Candidate Python path and exact evidence below; no native C99 integration, no promotion or production merges. Independent two-cohort 85% responsiveness and voice gate remain unqualified.

The twenty successful repairs covered five distinct domain topics. All four failed target followups concerned the amateurs inquiry; its tested halt went through the ordinary habit path. Full unit regression: 663 tests passed (92.488 s).
Historical replay: 123,691 prior turns compared exactly, zero changes. One legacy nondictionary probes file explicitly skipped (2026-12-12-referent-probe/probes.json).
