# Concert performance and audience judgment, 2026-12-26

Baseline ec407ef46dba49969872d26bc83319fdcefd7ad6 on isolated donor branch.
Actual response-conditioned visitors repeatedly received four generic repairs
on the concert card. This is an original bounded dialogue extension, not film
canon. Reuse the previously reviewed Wilcox/ChatScript contextual rejoinder
mechanism and existing exact visitor/history binding. Period context:
Edith B. Ordway, The Etiquette of To-day (1913), audience conduct and restrained
applause, https://www.gutenberg.org/files/22417/22417-h/22417-h.htm .
No borrowed dialogue or code. The performance event is the visitor's report,
not a new Pretorius memory about a concert he attended.

## Runtime and evidence
- pach_concert.ConcertVisit extends FlatteringLetterVisit; mode
  hybrid-integrated-concert-offline in evaluation/pach_visit.py, opt-in only.
  Exact opening, adjacent delivered response, visitor and stage guard,
  explicit bounded followthrough. No model calls, no action or commitment,
  no persistent knowledge claims. Unrelated, quoted, compound, expired or
  unbound followthrough falls through to previous implementation.
- Eleven frozen matched visits, 40 CLI turns: generic repairs 39 -> 18,
  one existing preference route unchanged. 21 concert responses. Initial
  response asked whether he finished after the visitor had indicated he did;
  final asks whether the remainder was worth hearing. Initial raw transcript
  preserved separately.
- Two reused adaptive cohorts, 120 turns each: generic repairs 91/93 -> 83/85,
  eight concert routes per cohort, other route counts unchanged. These are
  response-conditioned, not matched turn-for-turn or independent.
- Three author-aware transfer visits, 14 CLI turns: generic repairs 13 -> 6,
  one habit unchanged. Narrow paraphrases work; unrelated and isolated
  statements retain baseline. Not independent human evaluation.
- 366 unit tests passed. Historical CLI regression: see regression-final.json.
  Non-CLI referent fixture excluded explicitly.
- Representative original portrayal: distinguishes the player's courage
  from the quality of music instead of reflexive praise. Audience conduct
  is not evidence of actual musical correctness.

Commands from repo root:
python -m unittest discover
python evaluation/pach_visit.py --mode hybrid-integrated-concert-offline --cases evaluation/evidence/2026-12-26-concert/cases.json --output /tmp/concert.jsonl
python evaluation/evidence/2026-12-26-concert/adaptive_compare.py /tmp/existing-empty-directory
python evaluation/evidence/2026-12-26-concert/replay_controls.py
JSONL files chunked at line boundaries, concatenate lexical numbered parts.
No native MINIMUS, live LLM, current production or independent voice
qualification. No claim of 85% responsiveness or measured CPU savings.
Next: supper disagreement or a generic bounded social exchange abstraction,
not another bulk opinion bank.
