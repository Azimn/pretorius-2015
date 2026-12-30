# Native Pretorius WHY custody: whole-host integration receipt
2026-12-30 UTC (December 29 evening CT). Isolated research only.

## Result
The earlier 54-row synthetic helper regression passed again (44 held-out refusals and 51 older cases preserved); the full existing Python suite passed 728 tests in 116.613 seconds. The full C99 MINIMUS lifecycle actually built and ran with its ordinary authenticated transaction sequence, with three matched configurations and 12 independent two-turn sessions (24 delivered written statements). All scenarios were reset from the same enrolled founder. Each arm covered same actor "Why?", same actor "Why do you say that?", different actor, and intervening third-person statement.

| Arm | Direct grounded opinions /4 | Grounded WHY /2 eligible | Correctly withheld on /2 controls |
|---|---:|---:|---:|
| Current native source | 0 | 0 | 2 |
| Opinion donor | 4 | 0 | 2 |
| Opinion + previous WHY donor | 4 | 0 | 2 |

The native donor rendered a source-bound direct opinion: "I admire a handsome instrument. I will admire it considerably more when it tells me the truth." The expected source-bound reason was not delivered in any arm. All 12 follow-ups instead delivered the native uncertainty reply. No claim of ordinary native WHY qualification.

## Actual integration failure
A valid written ACK produces self-hearing but does not close the chosen converse commitment; the next situated native choice is refused if Telos remains open (trial 2). The existing provider lifecycle delivers, dispatches, then reconciles the signed completion before admitting a new choice. With that ordinary completion, the written self-hearing is at tick 3, completion at tick 4, next social at 5, scene at 6, next self-hearing at 7 in the normal no-intervention sequence. The earlier helper required the incoming social observation to immediately follow self-hearing. This constraint incorrectly refuses valid ordinary dialogue.

An experimental candidate permits one intervening tick only for a successful authenticated converse completion with matching old policy, native outcome and Telos ledgers, owned matching memory/event and unprotected evidence. The first candidate encountered malformed JSON from mixed metadata (trial 6); adding json_valid guards to all relevant metadata made native second-choice preparation succeed (trial 7), but a fresh executable invocation of expression preview rejected it. No candidate WHY was delivered. This repair is rejected for now and must not deploy. Next: investigate fresh preview's ownership/boundary initialization and revalidate the same proof at prepare, preview, ACK, replay and completion. Keep actor and interposition guards; rerun all arms and held-out controls.

## Reproduce
- Pretorius research branch pinned to 34bdb6d81647348925a3146c2a5b5eacafd82926 (nested previous donor archive).
- MINIMUS The-Doctor-Lives main pinned to 027d9f49582f3512c3b77f73ce8d25523a077a3d. Original reply and situated blob hashes 7288c9ce4c64378899e5b1ed40018d6f7c6eaf5c and b3f221c0d4ee621013e607397d34adaeb2732fdc.
- Tower founder from 2e2ffb0658dea77da4b6cece1b783ad236bf30ff.
- SQLite official header 3.46.1 and matching installed libsqlite3.so.0; system PCRE2. No LLM, native C99 host.
- Build from research/minimus/runtime using make PCRE2_MODE=system BUILD_DIR=build-prior CPPFLAGS='-I/path/to/sqlite-amalgamation-3460100' SQLITE_LIBS='-l:libsqlite3.so.0' all.
- Copy donor opinions.c, opinions.h, bank.inc from previous donor archive. Apply native-opinions.patch then trusted-binding.patch and build-opinions, adding -Idonor -DMINIMUS_PRETORIUS_OPINIONS500 to CPPFLAGS and donor/opinions.c to SQLITE_LIBS.
- Apply reply.patch and situated.patch, add -DMINIMUS_PRETORIUS_WHY to CPPFLAGS, build-why.
- Run python whole_host.py --root /path/to/minimus --tower /path/to/tower --out NEW_EMPTY_PATH; ARMS can select a candidate build. The script records raw native CLI outputs plus verified replies.
- Trial 5 is the complete matched comparison. Trials 1-4 show setup failures; trial 6 first candidate fails at situated choice, trial 7 JSON-safe candidate passes preparation but fails cold preview. Build logs, earlier donor results and exact experimental diff included.
- Controlled synthetic social events, scene observations and signed outcome receipts: not a natural autonomous decision or physical-world dispatch. All per-trial state disposable. No live character, main, production, databases or schedules changed.
Evidence archive SHA256: 4b68bd88bf0f4a7916edb5c3cd79c3d379b60d3931ae50cc00c1952479345574.
