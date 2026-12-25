# Participant-aware Expression trial

Base c1f4c832e8750e3cc334d28858539abe1ef223cf passed 661 tests.
Ported runtime and regression changes from recovery bundle tip
c51da3bb1f2c82c9945957ce0b0c2681cbac6ba7, keeping the live selector
and isolating reviewed predecessor checks in delivered_edges.py.
Historical evaluation logs remain in the original archive.

For a trusted single-threaded Python host, create one minimus_expression.Expression().
Call turn(participant, text) with a stable unique participant ID. Deliver speech
verbatim and echo receipt as previous on the same participant's next turn.
Call close(participant) on interruption, delivery failure or end of visit.
Closing discards local focus. Shared Individual memory writes occur during
generation and are not rolled back. Receipts enforce ordering only.
No native C integration or persistent session recovery is claimed.

Run python -m unittest discover from repository root. Local result
----------------------------------------------------------------------
Ran 689 tests in 8.585s

OK

expression_replay.jsonl records synthetic runtime turns with receipts omitted.
Reviewed edges cover science failure, good news, theatre and books.
Other entries retain the underlying topic policies.

## Process transport

Run `python expression_stdio.py` in the repository checkout. Send one
JSON object per line and read one JSON result per line. For a new session,
send {"op":"turn","participant":"example","text":"Hello"}.
For another turn, include the exact preceding receipt as "previous".
To end a session, send {"op":"close","participant":"example"}.
Invalid input or a mismatched receipt yields {"ok":false,"error":"invalid_request"}.
This is a trusted local transport; participant IDs are supplied by the host.
There is no native C99 client, durable queue, authentication or rollback.
An unexpected internal runtime failure terminates the process.

Publication-gate validation, 2026-12-21: the previous verified remote commit
9ca4bbad4d8d9e36e883790fdd2f4bd891429eb4 was fetched. A subprocess regression
exercised participant isolation, valid delivery, foreign/stale receipts,
malformed request recovery and explicit close through the actual transport.
Local unittest discovery: 690 passed in 8.990 seconds.

## Runtime evidence exposed to the host

Version 1 turn results include additive fields: calls (actual runtime
model-call count), retrieved (actual selected retrieval identifiers), and
recorded (the engine's recorded-memory identifier or null). These are
forwarded from the selected runtime trace. They are not inferred from the
speech. The host may use them for diagnostics, not as proof of conversational
quality or authorization. The process regression checks separate play and
novel references with zero calls and distinct retrieved IDs.

Scripted interleaving replay in expression_transport_replay.jsonl records
six actual generated replies with receipt tokens removed. The final unrelated
theatre reference receives clarification instead of a named-work rejoinder.
Both baseline and candidate full suites passed 690 tests locally. This is
development evidence, not fresh human validation or native MINIMUS execution.

## Host delivery validation, December 23

The cumulative host client through 3854878 passed all eight existing
test_expression modules' test cases locally. The new regression reproduced
three failures before repair. A repeated previous receipt, blank speech
and a boolean masquerading as version 1 now fail before delivery and
leave the other participant's receipt intact. Run python -m unittest
discover at repository root. All 698 tests passed locally after repair.
This checks immediate replay only. It does not authenticate the transport.

## Duplicate-field rejection

JSON objects with repeated keys are rejected before dispatch, including ambiguous participant and previous receipt fields. The new subprocess regression exercises valid contextual follow-through for two participants and unrelated clarification after malformed requests. Direct clone failed with DNS resolution error in this run. Full runtime execution is pending; no new dialogue quality result is claimed.

## Receipt ownership recovery reconciliation, December 24

Base 6c89344837846dfe748e2523ad362c2f0d1ae55e; recovery 19b8cbd26b3d9941aa5760ce96239cd0186ea457. Direct clone failed (could not resolve github.com, exit 128). Materialized the two standard-library modules in scratch and verified Git blob hashes against connector results. With recovery tests against the base client, unittest discovery ran two tests with one failing subtest (foreign receipt accepted). With the recovered client, both tests passed. Candidate blobs: 1072f6e33edb4f76ae525dc8a39f39f7e9a8b956 and 1f458861188dca5906951f4dd46c4868f94e982d. This is a callback fixture, not a live dialogue or full suite. Active receipt ownership only; no authentication or historical replay guarantee.
