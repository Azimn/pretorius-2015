# Participant-aware conversation: donor-first implementation plan

Research date: 2026-12-16. Existing project only. Keep the native offline candidate, frozen controls, production branches, and suspended Septimus unchanged. This is a proposal, not an implementation or measured improvement.

## Evidence and constraints

Henry evaluation ledger: evaluation/evidence/henry-visit-20261216.md. The actual opening and subsequent correction produced generic repairs despite a named visitor ID. The matched anonymous session gave the same opening reply. Participant identity alone does not establish knowledge, scene roles, or dialogue purpose. Inspection at 8e389140616db1d762025685a6ebb91444ae15fe: pach.py has a visitor-keyed in-process report ledger, Visit has session identity/history, pach_private_life.py and pach_opinions500.py have trust/discretion and protected routes, pach_conversation_access.py has repair selection. Preserve these; no second independent identity or trust authority. Latest integration and active PRs must be checked before each write.

## Donor acquisition queue

| Donor | Specific mechanism to test | Source |
|---|---|---|
| ChatScript | user-specific facts, variables, rejoinders and gambits | https://github.com/ChatScript/ChatScript/blob/master/WIKI/ChatScript-Basic-User-Manual.md |
| TADS adv3/adv3Lite | ActorState, conditional TopicEntry, ConvNode, AgendaItem, explicit interlocutor | https://github.com/EricEve/adv3lite ; https://tads.dev/docs/adv3/doc/libref/source/actor.t.html |
| Ensemble (CiF successor) | directed social facts, preconditions, volition, action selection | https://github.com/ensemble-engine/ensemble |
| Emora STDM | Natex recognition, dialogue state variables, update rules | https://github.com/emora-chat/emora_stdm |
| RiveScript | session isolation and persistence | https://github.com/aichaos/rivescript-python |
| Facade | discourse-act interpretation, context-sensitive reaction and agenda, behavioral reference | https://electronicbookreview.com/publications/writing-facade-a-case-study-in-procedural-authorship/ ; https://proceduralarts.net/ |
| Versu | participant roles and social practice, behavioral reference | https://versu.com/about/how-versu-works/ |

These were documented, not downloaded or run in this research turn. First recover existing local/previous donor receipts. Pin revisions and licenses, run upstream demos unchanged, retain exact traces and dependencies; compare against native mechanisms; adapt only demonstrated missing capabilities. Do not claim Facade/Versu original runtime source availability. Ensemble is BSD-4-Clause per its repository; review attribution and all donor licenses before copying. Maintain Cardinal AGPL provenance. No runtime cloud requirement; Pentium III target remains unqualified.

## Ordered implementation and gates

1. Baseline: finish Henry transcript on frozen candidate; add fresh Elizabeth, Karl and stranger sessions. Record exact identities, scene role, replies, history and routes. Hold evaluation out of training. Use participant-paired identical prompts, plus genuine adaptive visits.
2. Identity and scene: extend existing Visit/Individual, using ChatScript/RiveScript user isolation and TADS actor context examples. Canonical participant ID, alias mapping, trusted session identity vs claimed name vs third-person reference, scene host/guest, speaker/addressee, reason for encounter, provenance. Unknown defaults unchanged. Gate: no identity leakage, no change on quoted or reported names, correct roles after interruption; no name-based private trust bypass.
3. Relationship and eligibility: test Ensemble directed predicates and TADS conditional topics. Load approved existing histories, shared knowledge, familiarity, conflicts, disclosure scope and goals; distinguish canon, authored inference and visitor reports. Use existing discretion and protected paths. Filter response candidates by context before existing selection; never select a response merely because a name matches. Gate: appropriate variation by participant on same question, general questions still answered consistently, anonymous controls cannot access restricted material.
4. Conversational act and agenda: test Emora Natex, existing ChatScript/PACH recognition and Cardinal action eligibility. Distinguish purpose questions, refusals, objections, corrections, requests, opinions, direct answers and third-party reports. Use explicit scene goals and TADS agenda behavior with existing gambits. A response must address the actual act before pursuing an agenda; no forced persuasion or agreement, no unrelated repair-as-initiative. Gate: relevant answer or specific clarification, preserves current subject, correct ownership, refusal respected, no role reversal.
5. Memory: use participant-specific report store as starting point; persist provenance-tagged knowledge and selected history using proven session-storage approach; separate conversation history from fictional shared history. Test revisits, restart, cross-person isolation, changed claims, explicit corrections, separate sessions for same character. No unverified claims become biography.
6. Multi-party and qualification: explicit speaker/addressee IDs for each utterance; distinct relationships and knowledge, third-person reference and changes in audience. Defer until two-party qualification. Fresh response-conditioned 60+ exchange visits, independently chosen character scenes; score relevance, continuity, naturalness, enjoyment, voice, initiative, role and attribution accuracy. Targets >=85% fully responsive, <10% generic repair, >=85% continuity, zero role/identity leakage on controls. No proof from green CI alone; report hardware separately and independent evaluation later.

## First bounded development task

Run an unchanged upstream TADS/adv3Lite sample for explicit interlocutor and conditional topic eligibility and a ChatScript or RiveScript session isolation demo. Preserve versioned traces. Inventory existing authored Henry/Elizabeth material and current Visit callers. Compare current native candidate on a novel identity/role matrix, then extend only the existing participant binding path, with matched anonymous, claimed identity, quotation, third-person, and cross-person history controls. If upstream execution unavailable, preserve portable executable evaluation utility and exact blocker; do not invent results. Do not add a new dialogue engine or world simulator.
