# Named music preference pivot (2026-12-25 22:10 CT wake)
Parent: 3fe9ee81c8bd711310081e39e5c900262ba734a8.
The preceding transfer exposed a specific failure: after a terminal painting
response, "What do you think of chamber music?" returned a generic repair.
The same question also failed without any preceding topic. The existing
authored preference bank already supplies an answer and reason, so no new
biography or corpus entry is needed.

## Runtime and reuse
Opt-in CLI mode `hybrid-integrated-preference-pivot-offline`, implemented by
`pach_preference_pivot.PreferencePivotVisit`. Named, single, unquoted self-
preference questions may supersede only a zero-call repair. The exact delivered
pair, visitor and history length bind one immediate "why" question. An
intervening turn, different speaker, altered pair, fresh visit, or consumed
reason invalidates the binding. Existing substantive routes take precedence.
Source: `authored/dialogue/preference_bank.json`, blob
9fe30dee6e78877be8f6ae6d3b95bbc3b8ac3318, music entry E16-003 (authored mature
interpretive preference, not acquired memory or an established film fact).
This is a bounded lexical adapter and a reusable preference-followthrough
pattern, not proof of broad opinion understanding. No new claims of film
viewing, historical events or visitor authority.

## Evidence
29 paired constructed visits, 156 turns per mode: repair 47 -> 12,
35 exact repair replacements, no non-repair route displacement. One later
expired "why" remains a repair with different generic wording; negatives
are unchanged. The 18-turn post-build transfer has five repairs replaced
(10 -> 5), including the previous failed pivot. It is author-aware, not a
blinded held-out gate. 338 unit tests pass. Historical CLI case/probe/ack
replay: 3969/3969 unchanged excluding elapsed time and mode; one incompatible
non-CLI fixture listed in controls.json. Raw JSONL split at line boundaries
and complete, ordered by numbered parts. No model calls, no native MINIMUS
integration, no independent human or canon-voice qualification.
Run from repo root:
```
python -m unittest discover
python evaluation/pach_visit.py --mode hybrid-integrated-preference-pivot-offline --cases evaluation/evidence/2026-12-25-music-pivot/cases.json --output /tmp/pivot.jsonl
python evaluation/evidence/2026-12-25-music-pivot/replay_controls.py
```
Next test: a visitor who disagrees with the music preference or asks a
specific follow-up, without conflating authored taste with factual knowledge.
