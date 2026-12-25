# adv3Lite conversation-key reachability transfer

December 21, 2026. Pretorius baseline 49c60d9f240ac71a222deb6a8c04a527f99b0690.

## Original donor

Eric Eve's adv3Lite source was obtained unchanged at 5e7a6cdcad69ea1bf1c0a8eb2af817c9e3693a4e (https://github.com/EricEve/adv3lite/tree/5e7a6cdcad69ea1bf1c0a8eb2af817c9e3693a4e). In actor.t, Actor.getBestMatch and ActorState.getBestMatch prioritize active conversation keys, ActorTopicDatabase.getListableTopics filters active and reachable topics, and ActorTopicEntry.isReachable consults the actor's winning response selection for the prospective command. The actor's current state and player knowledge also constrain reachability. See https://jimbonator.github.io/tads-cookbook/adv3Lite/manual/convnode.htm and https://jimbonator.github.io/tads-cookbook/adv3Lite/manual/suggest.htm.

This is a Python adaptation of that selection mechanism at Pretorius's existing contextual move tier, using the existing visit's active card, actual preceding spoken line, trust and scope checks, and consumed responses. It does not implement the entire TADS parser, actor state system, or topic inventory UI. Existing explicit new subject, graph, archive, privacy and identity selection retain precedence. Context-specific entries win over general topic entries; conflicting equally specific entries abstain. is_reachable uses the same selector as actual delivery, so a merely stored entry cannot qualify by existence alone. The selector's reachability claim is scoped to this tier after higher priority routing has admitted it.

We also cloned FrobTADS at 05c44ba1876b3ff94b9044b0a3f1f62f6d1a252b and attempted to configure a compiler build. The environment had neither t3make nor CMake, and the configuration command failed with exit 127. The original library was inspected, not executed. No upstream runtime parity is claimed. The original license is retained separately.

## Implementation and measurements

Existing contextual move rows now support a specific preceding delivered line, licensed generic dialogue acts, question/statement scope, consumption and recent-output guards. The existing public detail progression accepts a recognized request for elaboration after a delivered contextual reply. Added a single source-bound art consequence entry using the existing artist anecdote. No new biographical event. Existing reason and elaboration act recognition expanded, with exact whole-turn matching retained.

Frozen authored development replay, eleven conversations and 31 turns per arm: 16 repairs before, 8 after. Three positive sequences (painting, drawing, clock opinion) improved; eight controls unchanged exactly (ability versus taste, missing referent, switch, release, quote, compound, unrelated, privacy). Zero model calls. Six new tests exercise reachability as actual selector winner, priority and ambiguity, recent/used details, continuation, transfer to other cards and safety controls. Full unittest discovery 654 passed. These are scripted development results, not independent human believability evidence.

Reproduce with python evaluation/reachability_replay.py /path/to/checkout. Run python -m unittest discover. Raw before/after outputs included.
