# Native Pretorius donor: declared departure after report exchange

2026-12-30, 15:10 Central wake. Isolated opt-in MINIMUS Expression donor; not production. Parent Pretorius 3255af713be78467bf932f7198577a0336b9b439. Native runtime base 027d9f49582f3512c3b77f73ce8d25523a077a3d, with previous full personal-account patch.

## Failure and mechanism

A visitor who explicitly says they must leave after several acknowledged exchanges should not be greeted as if they just arrived. The previous native runtime reopens with a generic tower question. Reuse the existing actor-specific, authenticated report-context seam, but classify a single unquoted, exact first-person departure utterance separately. The response is original authored dialogue, "Then I shall not detain you." This expresses acknowledgment, not permission, actual physical departure, a Telos state change, or a simulated action. Source memory is bound to the prepared intention as departure_memory_id; cold preview and ACK recompute source and line, verify digest and require the actual prior acknowledged receipt. No inference or additional memory bank. Requires the existing PERSONAL_ACCOUNT and REPORT chain feature flags plus MINIMUS_PRETORIUS_DEPARTURE. Without the last flag behavior remains the control.

## Design sources

- Aiden RiveScript 2015, [pinned std-salutations.rive](https://github.com/aichaos/aiden/blob/6921d4786fe5fc484da319e46496c4608ebe9952/std-salutations.rive), blob cc7021ffe56805b814f661595e63f38c62d2c49d, CC BY-SA 4.0. Inspected the separate farewell array/route and distinct named response. We borrow the distinction, not the wildcard, utterances, code, or random outputs. The wildcard would misclassify quoted and negated examples in this architecture.
- Emily Post, Etiquette (1922), [Project Gutenberg](https://www.gutenberg.org/files/14314/14314-h/14314-h.htm), section "Taking Leave Of One You Have Just Met": a relatively brief reciprocal acknowledgment is appropriate; no obligation to start a new topic. Social-historical source, not movie canon or a voice validation.

## Reproduce

Use the exact donor revision and initial enrolled synthetic cartridge documented in reproduce.sh (SHA256 35cb3f2492220fec683a0e733ee74d6ce0785665e935c0615a21e236adc9c7d2, preserved in earlier owner recovery archive). SQLite headers from official SQLite 3.46.1 archive; hashes in script. Apply previous full patch then incremental departure.patch, or use full-native-departure.patch against the pinned clean donor. Build C99 with all existing flags, compare feature flag off/on. No LLM, no production database. Run fixture and previous fixture with stated intended change; exact input, output and final case verdicts appear in host-traces.tar.xz. The transcript sink and provider outcome are synthetic, authenticated lab inputs. The harness checks rejected invalid ACKs, read-only preview, repeated valid ACK and historical readback; no row edits after enrollment. summarize.py compares actual replies and intents, not only route counts.

## Limits / handoff

This narrow implementation applies only after the existing authenticated same-actor reported-speech chain, without intervening events. Other visitors, unresolved/compound questions, location-directed statements, negation and quotations do not activate a farewell. It does not yet generalize to arbitrary conversation predecessors or manage actual visitor movement. Next: qualify departure after an authenticated ordinary personal-account reply, then test a resumed conversation after a closure without inventing departure or automatically forcing a new topic. Independent human/film/voice qualification and Pentium III resource proof remain open. Main and MINIMUS branch untouched.

## Executed results

- Matched 13 five-turn cases: 8/13 baseline to 13/13 candidate. Five intended closure fixes and 60 unchanged corresponding replies/intents (130 actual signed written turns across arms). No other changed outputs.
- Prior 11 five-turn cases: 11/11, including one intentionally changed departure case (55 further signed written turns). All 185 turns used actual native selected conversation, preview, authenticated written sink ACK and synthetic provider outcome.
- Native candidate/binding tests: 14/14 scoped controls plus five binding cases and condition parser controls. Quoted elliptical segment regression 22/22 with existing flag, 11/22 control without that flag; not counted as this departure improvement.
- Example: after the visitor reports others' comments, Pretorius requests their own account. Visitor: "I must be going." Previous: "Good day. What brings you to the tower today?" New: "Then I shall not detain you." Quoted farewell, negation, mixed question, location-directed utterance, other actor and intervening event all preserve their previous responses.
- The fixture ID wrong-predecessor is retained from pre-test drafting; it actually tests an alternate authenticated reported predecessor rather than an unauthorized predecessor. Actor and intervening-event negatives supply the custody contrast.

This is author-aware synthetic functional evidence, not a blinded conversational-quality rating. No production changes.
