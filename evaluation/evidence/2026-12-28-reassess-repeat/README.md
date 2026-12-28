# A bounded second formulation of a provisional judgment
2026-12-28 UTC and Central. Parent f35d8f1865546ac2530675f38442076990652a7a. Opt-in isolated Python donor.

A visitor may ask for the same opinion a second time because the first formulation was unclear. The previous candidate discarded the delivered provisional judgment and asked the visitor to clarify their subject. New ReassessRepeatVisit admits one restatement of that actual judgment if immediately followed by one of three narrow requests for the current view. It verifies the same actor, precise initial report and reopened question, unresolved closure, optional acknowledgment, and exact previous assessment. It keeps positive and contrary reports distinct; continued uncertainty produces reservation rather than invented certainty. There are twelve original topic/polarity formulations and one reservation formulation. The second answer is not a durable opinion update or a new fact. Further repeat, pivot, quotation, negation, compound, unrelated subject or unbound prompt expires the slot. Original mode and default remain unchanged.

Example for the obedient apparatus: after a visitor reports that it could register only the desired result, the Doctor restates his suspicion about the apparatus rather than asking what the visitor means. He explicitly notes that it is the visitor's report, not his own examination.

Matched frozen replay before candidate: 5,946 turns each, repairs 882 to 738 (144 new restatements: 48 positive reports, 48 counterfindings, 48 unresolved reports). 5,766 exact rows; 36 additional generic repair wording changes on third requests, still weak. All other matched negative controls unchanged. Six response-contingent visits, 105 turns per arm, repair 18 to 6; visitors pivoted on actual restatement rather than returning another clarification. Not a matched adaptive quality score. CLI returns all 5,946 input/reply pairs identically to direct candidate. Zero model calls.

Fourth-cycle calibration, source-grounded:
- PARRY's 1972 dialogue, recorded in RFC439 (https://www.rfc-editor.org/rfc/rfc439), shows complaints about repetitive questioning but also recursive return to the same subject. Preserve the possibility of objection without importing pathology or a looping topic.
- Wilcox, Suzette author account (https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md), basic and advanced manuals (https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Advanced-User-Manual.md), and Rose control description (https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Overview-of-Input-to-Output.md): an already used answer can be disabled or a distinct responder can handle recurrence; context is per conversant. Repository lists MIT license; no imported code, patterns or lines here.
- Wallace's AIML specification draft (https://github.com/drwallace/AIML-Spec/blob/master/aiml.md) uses explicit prior-response history; our verified receipt rather than acting on question words alone prevents false reuse. No imported AIML content.
- McClelland cue sheet (https://eprints.whiterose.ac.uk/id/eprint/118268/13/Tables.pdf#page=3) identifies entrance and box visit cues 6/7 in the 1935 film; the source is a secondary cue sheet and cannot certify dialogue fidelity. TCM returned regional unavailability; no film playback claimed. Keep character restrained, capable of dry objection without stock hostility. No music or film content reproduced.
- Period source: Mill, A System of Logic, seventh ed. (1868), Book III ch XIV (https://www.gutenberg.org/files/35421/35421-h/35421-h.htm), on provisional reasoning. No claim of the Doctor having read it.

Commands from repo root:
```
python evaluation/evidence/2026-12-28-reassess-repeat/replay.py baseline
python evaluation/evidence/2026-12-28-reassess-repeat/replay.py candidate
python evaluation/evidence/2026-12-28-reassess-repeat/adaptive.py candidate
python -m unittest discover
python evaluation/evidence/2026-12-28-reassess-repeat/replay_controls.py
python evaluation/pach_visit.py --mode hybrid-integrated-reassess-repeat-offline --cases evaluation/evidence/2026-12-28-reassess-repeat/cases.json --output /tmp/reassess-repeat.jsonl
```
Raw archive: concatenate sorted parts to transcripts.zip, then verify archive and individual raw hashes against raw.sha256. Historical control replay and test receipt below. Native C99, independent human dialogue and film qualification still pending.

MINIMUS Expression: retain one prior assessment receipt, actor/topic/report/closure source references, optional acknowledgment reference, and one next-input eligibility flag. Select a second formulation only if the source chain remains valid. Do not mutate belief, action or commitment state. Next: an explicit third request may call for a short justified refusal to repeat, but evaluate against an honest new question first. 

Historical control receipt: 24,311 turns, 24,275 identical. Exactly 36 deliberate improvements to previously frozen repeat prompts (18 direct, 18 acknowledgment path); no other historical turns changed. One non-dictionary fixture skipped. All 614 unit tests passed after restoring the missing canonical event archive from the base bundle and verifying its exact parent Git blob hash; first test attempt had five missing-file errors, not behavioral failures. All source and matched fixture blobs verified against the parent.
