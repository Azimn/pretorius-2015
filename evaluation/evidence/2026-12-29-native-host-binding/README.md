# MINIMUS trusted native opinion activation and lifecycle fence

2026-12-29, 4:10 PM CT wake. Pretorius isolated parent d2d0ed5a3e87b54fdef1b867ecdd589282d1f612. MINIMUS main inspected at 1488d436b518ac0cbdfe6280af4c087ac972110d. Exact current certified_situated.h blob b3f221c0d4ee621013e607397d34adaeb2732fdc and certified_reply.h blob 7288c9ce4c64378899e5b1ed40018d6f7c6eaf5c independently retrieved. Existing native donor header candidate blob b5a9386ca39a7c2bc48cb84abe9676c2460c1bcf (parent evidence). No production edits.

## Defect

The previous donor can emit 500 authored opinions only if a trusted host has set an internal renderer version. The actual situated host did not set that property anywhere in its existing preparation function. Therefore using the previous renderer patch alone is not meaningful integration. Merely placing a user-provided renderer hint in policy-state JSON does not and should not authorize activation.

A second concrete defect was found during real execution: an old reader recognizes neither grounded_opinion_reply nor its renderer ID. The old validator regards this unknown intention as a non-reply, then resolves the outer intention without resolving the selected visitor question. The pre-fence trial actually produced status=resolved while Rosa's question remained unresolved, in a fresh on-disk fixture. A known condition happened to ACK in the older reader because its wording was unchanged; it was not an authorized new-version reader. Both results are preserved in downgrade-before.jsonl.

## Implemented portable patch

- Apply the earlier native-opinions.patch (bank, header and renderer), then this directory's trusted-binding.patch to the exact above MINIMUS source. Link opinions.c, place opinions.h/bank.inc adjacent as documented. Compile the trusted host with MINIMUS_PRETORIUS_OPINIONS500 to select the immutable P99_VERSION only after its existing exact owned reply-candidate admission. Default new binaries link/read existing version 2 records but do not select opinions for new records unless that compile-time option is enabled. Original pre-patch binary remains a control.
- Actual expression_prepare_conversation now writes renderer version and lifecycle_version=2 together in the existing owner transaction. No field from visitor, model or pressure-state JSON controls the renderer. The existing candidate gate, action choice, privacy, source ownership, observation precedence and public/private boundary remain intact.
- Actual co_expression_intention verifies the lifecycle version with exact 64-bit integer comparison. Legacy version 1 records retain existing behavior except refusing the new P99 renderer without its version 2 fence. New version 2 requires exact P99 version. The old reader's existing v1-only validation rejects intact v2 records rather than partially acknowledging them. This does not protect arbitrary out-of-band corruption of all persisted fields; the actual cartridge/seal and trusted store remain essential.
- Downgrading to an older binary must not be used as a recovery strategy for prepared or resolved v2 records. A new binary with activation disabled can acknowledge/replay already prepared v2 work using the linked immutable bank.
- No automatic follow-up/WHY context activation, no new character history, no goal or relationship modification. The authored lines remain original reference material, not actual acquired memories or film quotations.

## Executed evidence

The two tested functions were extracted verbatim from the pinned production header, except the explicit patch; the harness uses real system SQLite, OpenSSL SHA-256, exact owner/event fixture rows and independent processes. Fixture schema/ownership table and receipt are synthetic, and the unrelated activity renderer is a deliberate fail-if-reached stub. We do not execute full native Tower, real authenticated sink, native motor selection, or self-hearing commits. The harness calls the actual preparation and intention validator with a simulated receipt and fake self-memory/event IDs; no line was actually delivered outside the laboratory.

17 pre-frozen cases x three actual C arms = 51 rows. Original host vs patched host with activation off retained exact normalized prepared/acknowledgment records and emitted bytes in all 17 paired comparisons. Enabled host produced original, character-specific exact reply on three probes (two distinct topics, one repeated under untrusted renderer hint), vs three uncertainty replies. Ten rejected candidate-scope controls retain exact ordinary greeting and unchanged selected status; unknown, indirect and compound questions remain uncertain; explicit bodily query retains exact output. In all 51 rows the other actor's event intent was unchanged. 51 separate-process previews and cold intention replays were byte-identical, wrong receipt and second ACK rejected. The selected status only changes on the exact existing admitted question.

Five separately frozen cross-version cases: 15 old reader preview/ACK/replay attempts rejected without writes; 25 deliberate version/renderer mutations rejected by new reader without writes, including large integer alias 4294967298; five disabled-new-build ACKs and ten enabled/disabled cold replays preserve actual selected intent and unrelated actor. The old preguard defect and fixed cases rerun, with identical UBSan output. Existing exact MINIMUS query fixture 14/14 unchanged. Parent native bank, real participant slice and binding controls re-executed independently.

Actual utterances:
- Rosa: What do you think of a perfectly obedient experiment? -> An experiment that always agrees with me has become either very fortunate or very badly brought up.
- Henry: How do you feel about a polished instrument? -> I admire a handsome instrument. I will admire it considerably more when it tells me the truth.
- Indirect unfamiliar form -> I heard your question, but I cannot give you a reliable answer.

No model calls in this source-bound experiment. Prior parent memory/size/32-bit object measurements are not full host or physical Pentium III measurements. No new quality rating is claimed. Human final gates, actual authenticated Tower delivery and continuation from verified same-actor self-hearing remain open. Next use actual signed runtime receipts and real world participants, then typed WHY/challenge/related context only from exact acknowledged prior card, not last global output.

## Reproduce

From this directory: sh reproduce.sh. It checks original Git blobs and frozen fixture hashes, regenerates both exact slices, checks patch application, builds actual C99 source with strict flags, executes 51 rows and five lifecycle cases including UBSan, reproduces preguard failure. The existing previous native-opinions/reproduce.sh tests all 3,521 bank calls, 1,063 host rows, 70 former native rows and 20 binding rows. Full source archive supplies all donors. See raw host-v1/host/lifecycle/downgrade JSONL. See previous conversation-first and film fidelity constraints, with prior donor recalibration in disclosure-continuity. No film viewing claimed; next scheduled fourth cycle recalibrates source donors.

## Footprint and regression
Strict x86-64 laboratory link sizes (text+data+BSS): baseline 23,117 bytes, patched activation-off 183,140 bytes, activation-on 183,588 bytes. The same immutable bank is linked into both new builds so an off build can safely finish v2 work. The difference between new off/on is 448 bytes in this harness; this is not full native host memory or target timing. Existing 728 project unit tests passed. The existing 3,521 bank matches, 1,063 prior host rows, 70 former native rows and 20 binding rows were replayed exactly, including UBSan.

The current historical replay also passed 139,793 compatible turns with zero changed outputs; nine listed incompatible cases were explicitly skipped (see historical-controls.json).
