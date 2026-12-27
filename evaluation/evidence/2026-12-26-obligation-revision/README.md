# Visitor-scoped correction of social obligation, 26 December 2026

Parent `184d0118fb1e0c5e0a13a97cd02cb8165fae5d2c`; main was `5b91a4dc1d03d8358300f360173a82cf54e21383`. Reconstructed 368 relevant repository blobs with exact Git object verification. Prior opt-in path conversed about invitations but dropped the live frame on an explicit correction, then repaired all subsequent questions as if no prior invitation had existed.

## Runtime change

`pach_obligation_revision.py` extends the verified SocialObligationVisit, with new opt-in `hybrid-integrated-obligation-revision-offline` in evaluation/pach_visit.py. `revision(frame,raw)` is a portable pure function: accepts seven existing event types plus explicitly scoped reports; returns revised, confirmed, or intention with an updated/unchanged frame, or no match. Only an exact previous visitor/input/delivered reply binding and zero-call repair allow substitution. Full-match explicit correction can revise the report of acceptance in either direction, but an intention to accept or withdraw does not enact either. Mismatched event, compound turn, quoted/conditional language, closure, absent or different visitor, and invalidated delivered reply do not admit correction. These are visitor statements, not verified external facts, actual commitments or authorization. No LLM calls or persistent state changes.

Period reference: Emily Post, *Etiquette in Society, in Business, in Politics and at Home* (1922), section on broken engagements and dinner invitations https://www.gutenberg.org/files/14314/14314-h/14314-h.htm (lines 2626-2627 retrieved Dec 26). Her distinction between established engagements and flexible arrangements supports retaining the status of a previous promise until an actual revision. The Doctor's text is original authored dialogue, not a quote from Post or a film. Reuses the PARRY/ChatScript/Wilcox/ALICE adjacency and prior-output donor methods examined 08:10 CT; no imported code or new audiovisual claim.

## Executed evidence

13 frozen matched visits, 51 actual CLI turns per arm, fixture hash saved before candidate edits. Generic repairs 27 -> 11 (16 resolved), seven explicit correction/intention routes and nine subsequent ordinary obligation replies restored, 35 turns unchanged including six adverse visitor groups. All five old habit replies unchanged. The first wording incorrectly implied a refusal had already occurred; revised to distinguish no promise from actual refusal. Fresh author-aware response-conditioned transfer across five events, 25 turns per arm: 15 repairs -> 0, five correction/intention routes, one prior habit retained. This is a narrow authored experiment, not blinded performance or 85% broad gate. 395 unit tests passed. All 4,614 historical CLI turns unchanged; one non-CLI fixture excluded, listed in controls.json.

Reproduce from pinned parent using this directory and changed source files:

    python evaluation/pach_visit.py --mode hybrid-integrated-social-obligation-offline --cases evaluation/evidence/2026-12-26-obligation-revision/cases.json --output /tmp/before.jsonl
    python evaluation/pach_visit.py --mode hybrid-integrated-obligation-revision-offline --cases evaluation/evidence/2026-12-26-obligation-revision/cases.json --output /tmp/after.jsonl
    python -m unittest discover
    python evaluation/evidence/2026-12-26-obligation-revision/replay_controls.py

Raw transcripts partitioned into consecutive numbered JSONL chunks; concatenate each prefix lexically to restore original. Adaptive transfer script requires new empty output directory. Next: distinguish actual withdrawal from intended withdrawal and reports of the host's reply, while preserving no action/authority semantics. C99 MINIMUS Expression may port the bounded transition and original authored reply bank using explicit visitor/turn custody. Native organ integration, live model quality, CPU reduction at matched quality and independent film/voice scoring remain unqualified. No main, other branches, prototype or canonical memory changes.
