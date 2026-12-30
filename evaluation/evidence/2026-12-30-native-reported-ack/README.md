# Native reported-speech acknowledgment (2026-12-30, 11:10 AM CT wake)

## Actual defect and narrow experimental change

Source baseline: Azimn/The-Doctor-Lives 027d9f49582f3512c3b77f73ce8d25523a077a3d with the prior full native elliptic quote patch on Pretorius 9acb3b7aa5cc479c87ce93a23084d5b4bf98e19f. This wake leaves main and other branches untouched. The previous experiment correctly withheld direct question classification for "He said \"Why?\"" but the actual native reply restarted the conversation. This is a discourse-sequencing defect, not a parser defect. We draw on the previously calibrated topic/rejoinder sequencing and public dialogue custody, not imported lines or a new corpus.

Opt-in MINIMUS_PRETORIUS_REPORTED_ACK in certified_situated.h introduces a single original, nonasserting acknowledgment: "Hm. I wonder what prompted that." It can replace a neutral greeting only for an immediately preceding authenticated, owned social memory with one complete quotation-marked lexical span, no direct question/event intent, a bounded He/She/They said introduction, same selected present addressee as an already acknowledged earlier reply, and one or two ticks since delivery (one permits ordinary outcome closure). Protected memory, an intervening actor, wrong actor, unresolved earlier questions and other forms are excluded. It does not adopt the reported statement as fact, answer the quoted speaker, choose an action, create/resolve an event intent, or alter the sink protocol. The exact heard memory ID is in the prepared audit; cold preview and ACK recompute the bounded selection and validate the acknowledgment digest. Existing direct question priority and ordinary condition/report paths are unchanged. Full patch starts from the pinned native donor; incremental patch starts after the previous full elliptic quote patch.

## Execution and actual utterances

Eight frozen synthetic two-turn scenarios, two native build-time arms. Each used the actual C99 host, real signed sensory ingestion, selection, preview, writing to a local transcript, refusal of incorrect ACK without change, successful signed ACK, exact replay, synthetic signed Telos outcome closure and historical preview/replay. No model or manual editing of live records after enrollment.

| Scenario | Off | On |
|---|---|---|
| He said "Why?" | Good day. What brings you to the tower today? | Hm. I wonder what prompted that. |
| She said “The lens is cracked.” | same greeting | same new acknowledgment |
| They said 'What happened?' | same greeting | same new acknowledgment |
| Why? | Polishing belongs to the case. I had hoped your confidence belonged to the instrument inside it. | identical |
| He said "The flask is clear." Why? | I heard your question, but I cannot give you a reliable answer. | identical |
| Same quote, different actor | greeting | identical |
| Same quote, intervening actor | greeting | identical |
| Unquoted report | greeting | identical |

Expected routing 5/8 off, 8/8 on, 32 actual written replies across 16 conversations. The first replies all retain the existing opinion. Three narrowly scoped misses repaired; five matched controls unchanged. This is author-aware development evidence, not independently assessed character fidelity. Wrong actor and unquoted controls intentionally preserve baseline, not claims that those greetings are natural. Repeated reported speech across consecutive turns remains untested and the narrow gate cannot treat an acknowledgment itself as prior reply custody. No broad adaptive gate or independent human rating.

Builds: off 806,584 bytes; on 810,776 bytes on this modern host, neither a Pentium III runtime nor speed qualification. Existing parser controls: 22/22 candidate (11/22 previous parser control), 35 structural + 9 rejection cases per arm. Five binding, 15 condition, 14 scoped SQLite controls passed. Full historical Python suite not rerun. No production deployment.

The first candidate build failed strict C99's 4095-byte string length; split query into allocated fragments. Initial runtime then rejected four cases due to malformed unrelated metadata JSON in a join. Guarded JSON extraction fixed the issue; original failed attempts and final outputs retained in host-traces.tar.xz (SHA256 b2cb0fe06aa6a8bda7f77d35954b139f07e62794400cf5818bc55cfde321aae2). Actual commands, stdout/stderr, audited intents, and sink bytes are in captured JSONL, not generated reconstructions.

## Handoff
Run reproduce.sh with clean pinned donor checkout, original SQLite headers, original synthetic enrolled DB from native reason supplement recovery, new output directory. The earlier archive and known hash are referenced in prior evidence. Build flags and exact files in reproduce.sh; original authored bank unchanged. The included harness was reused unchanged from the elliptic quote run. Separate controlled provider outcomes are not independent perception or genuine human dialogue.

Next: exercise three-turn reported speech followed by genuine question and repeated/changed reports. The current bounded gate intentionally stops at an earlier authenticated reply, so a subsequent report may fall back to greeting. Qualify a general turn-bound nonasserting acknowledgment only if it retains actor and event provenance, avoids rote replies and does not suppress direct question or disagreement. Do not promote either extension before full regression and independent voice qualification.
