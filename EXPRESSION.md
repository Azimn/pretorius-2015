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
