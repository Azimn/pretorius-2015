# Encounter-purpose experiment and MINIMUS Expression handoff

Date: 2026-12-16. Parent candidate df766c04ff88142452ad3a71a385f325758721e9. Isolated branch research/encounter-purpose-20261216. Earlier Henry evidence: evaluation/evidence/henry-visit-20261216.md. Existing roadmap: evaluation/PARTICIPANT_AWARE_CONVERSATION_PLAN.md.

## Implementation
- fe58128dc4c782d6a69b29016e319a2ddc36a718: optional host-supplied EncounterContext and bounded purpose-question selection in pach_unified.py, RecollectionVisit.
- ce9f6d59c22bc800695144280b279c4de9d166fa: test_encounter_purpose_20261216.py, role reversal, unknown context, quotation, third-person attribution, ordinary topic and selected-history controls.
- 661d4ced26fb256363868853f4f225d913153a81: normalize recognition case after inspecting pach_observation.clean.

Existing visitor identity is authoritative; dialogue text cannot create encounter metadata. The host supplies speaker, host, guest and purpose. Only an explicit single-clause purpose question with matching host/guest and the supported collaboration goal can replace a zero-call repair. No trust or disclosure upgrade. Selected speech replaces the unspoken repair in history. Existing no-context behavior is retained. The two response lines are original experimental realizations of the explicitly supplied purpose, not film quotes or imported donor code.

## Reusable interface
RecollectionVisit(Individual(), "Henry Frankenstein", encounter=EncounterContext("Henry Frankenstein", "Henry Frankenstein", "Doctor Pretorius", "scientific_collaboration"))

MINIMUS Expression can evaluate the analogous explicit speaker/addressee, encounter role and existing communicative-intention fields before selecting a response; use the current native C99 state and permissions rather than importing this Python runtime. No MINIMUS branch changes. This is an experimental handoff, not qualified donor promotion.

## Provenance and limits
TADS actor-context design reference from the participant roadmap; not copied code or an upstream execution. Current CI results must be read from Actions for the exact corrected head; no success claimed here. No general relationship registry, compound-turn coverage, open-ended intention recognition, persistent relationship memory, or fresh conversation qualification. Next: evaluate actual corrected-head traces; if valid, preserve the intent across a response-conditioned objection rather than adding more isolated replies.
