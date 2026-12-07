# Unified Pretorius authored corpus

Snapshot: 2026-12-07. Main remains the previous runnable control. This integration branch centralizes authored assets without automatically activating unqualified speech or merging competing conversation engines.

- master-utterances.jsonl: exact normalized text index, with every original source locator, blob SHA, contextual origin, and applicable private-life gate preserved.
- inventory.json: reproducible counting scope and breakdown.
- catalog/: the uncollapsed declaration records used to construct the index.
- hourly/: all six original chat-authoring batches, 72 packets including exclusions and follow-ups.
- branch_sources.json: pinned branch-only source assets restored in their original paths.

The index is a research and authoring inventory, **not a runtime answer bank**. A duplicate sentence is not a duplicate rule; context, speaker ownership, exclusions, trust gates, and history prerequisites remain attached to original sources. Do not select a private-life response from the flat text index. Preserve the original engines and developmental records as controls.

Counts cover structured authored sources and explicit RiveScript reply declarations. Native ChatScript scripts and Python-embedded speech are not included in the exact-text count, nor are training transcripts or historical event prose. Source retrieval and selection need separate runtime verification.

Run from repository root:

    python -m unittest test_unified_dialogue_inventory

Next integration task: use one offline PACH candidate, selectively adapt source records with their recognition and context boundaries, compare to main and native controls, then qualify before replacing main.
