# Native conversational solicited personal account, 2026-12-30

This isolated donor increment uses actual MINIMUS C99 runtime on the pinned
The-Doctor-Lives source 027d9f49582f3512c3b77f73ce8d25523a077a3d,
plus the previous Pretorius native-report variation patch at
feecf1797dd9fbf72e9e2b557905dbb7dbfe4ce3. No main/production changes.
The preceding fourth-turn study invited an account but did not recognize
a visitor answering in their own words. The new fifth-turn experiment
tests that specific response to the invitation, not general conversation.

## Mechanism

Opt-in MINIMUS_PRETORIUS_PERSONAL_ACCOUNT (requires the existing reported
variation chain) extends the existing source-bound rejoinder. A single
unquoted, non-question lexical span beginning with "I thought", "I think",
"I saw" or "I did not see" can receive an original acknowledgment only
after the exact delivered "I should prefer your own account of the matter."
The actor, source, owned memories, digests, acknowledged written sink,
absence of intervening conversations, temporal adjacency, and protected
tags must still pass the existing checks. Prior quoted speaker remains
distinct from the visitor. Record personal_account_ack and its own
personal_account_memory_id, not reported_speech_memory_id. Preview/ACK
rederive the binding and check intent kind, digest and source ID. This
does not establish observation truth, infer an emotion, or consume an
unrelated question. Fixed lexical forms are deliberately bounded.

In the baseline the visitor says "I thought it was careless." immediately
after the invitation and receives a new greeting. The candidate answers
"At least that is your own opinion." A visitor's "I saw a crack in the
lens." receives "That is a more useful account." The response lines and
negative fixtures were set before implementation; the personal-account
intent label was refined from the existing reported-speech label to keep
the provenance semantically distinct. The old closure/other actor greeting
is not a quality success; controls score non-interference, not naturalness.

## Reproduction and provenance

Use reproduce.sh with a fresh exact native checkout, SQLite amalgamation
3.46.1 headers (hash checked), prior enrolled lab initial.sqlite3
(hash checked), and a new output directory. The original enrolled DB is
the fixture in the earlier native reason supplement archive, not a user
database. Harness records all CLI commands/replies and checks cold process
preview, invalid ACK refusal, valid ACK, identical replay and completion of
the controlled conversation intention. Provider completion is synthetic,
not an external action. No language model, actual visitor or voice. Raw
JSONL includes full inputs, responses and custody. Host x86-64 Linux timing
is not Pentium III qualification. No broad adaptive/human voice gate has
been met. Preserve all preceding experimental arms.

Prior calibration at 2026-12-30-native-reported-variation/calibration.md
used PARRY actual transcripts and Wilcox topic/rejoinder sequencing; this
increment follows that same delivered-turn relationship, no donor phrases
imported. First substantive cycle after calibration. The current source
patch is independently reversible and portable to the exact pinned native
checkout. The next test should address the genuinely poor conversational
closure and avoid repeated greeting fallback, not add more arbitrary
phrase variants or equate lexical prefix with semantic understanding.

See summary.json and host-traces.tar.xz for executed results.
