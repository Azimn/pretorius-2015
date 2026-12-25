# Generic conversational topic reachability

December 21, 2026. Baseline: 772a9939d12caae84d56257881715223fac90a06.

The prior [adv3Lite transfer](../../evaluation/evidence/2026-12-21-adv3lite/README.md) adapted conversation-key precedence and winner-based reachability from the pinned original implementation. This increment extracts a character-independent selector, with no character data, parser, world model, or third-party runtime dependency.

`topic_reachability.py` accepts a caller-owned TopicState and arbitrary TopicEntry records. Register entries using any hashable topic and key. Supply the actual active topic, licensed keys, used entries, recent responses, and permissions from your own visit. Candidate cue matching and authorial access decisions happen in adapters. The selector filters permission, topic, active context, cue match, one-time use and recent speech before preferring contextual entries and explicit priority. Equal priority ambiguity abstains. is_reachable calls that exact selector; it is not an inventory-membership test. The claim is scoped to the tier in which the selector runs.

This is shared by contextual card moves, public story/detail rotation, public thread continuation (stories and opinions), graph node edges, and the two existing scene adapters. Graph edges require a fresh actual spoken graph receipt. Existing native and privacy routes retain precedence. Exact named switches can use existing public story labels and the existing opinion title index if unambiguous; graph labels retain their own access policy, and mapped withheld graphs cannot be reopened through the new story adapter. No new character facts or subject-specific rejoinders were written. The generic English act recognizer now accepts additional closed elaboration forms. Public elaboration acknowledges exhausted detail rather than repeating it immediately. Legacy direct-question rotation behavior remains intact.

Example of reuse:

```python
from topic_reachability import TopicEntry, TopicState, select, is_reachable

entries = [
    TopicEntry("general", "fruit", "Fruit ripens over time."),
    TopicEntry("specific", "fruit", "The ripe pear is softer.",
               keys=frozenset({"pear described"})),
    TopicEntry("other", "tools", "The hammer is on the bench."),
]
state = TopicState("fruit", frozenset({"pear described"}))
assert select(entries, state).ident == "specific"
assert not is_reachable("other", entries, state)
```

## Evidence

Run `python evaluation/generic_reachability_replay.py /path/to/checkout` against the baseline and candidate. The before and after JSON contain the actual delivered lines, retrieval route, IDs and call counts for 21 conversations, 58 turns each. Repairs: 44 before, 10 after. Eight graph/boundary/negative-control conversations are exactly unchanged. Zero model calls. The ten named public story subjects have no repair on the opening and two elaboration probes; seven limited-detail cards explicitly exhaust instead of repeating their single detail. These are authored development fixtures, not independent conversational grades. No claim of 20-minute conversational believability or support for unregistered subject content. The exact card IDs provide candidate topic labels, not a comprehensive authorial review of every opening's naturalness in a free-form introduction. The original adv3Lite runtime was not executed in this increment.

Run `python -m unittest discover` for the complete regression suite. Seven added tests include three synthetic non-Pretorius topics with identical dialog keys, true winner reachability, disjoint topic scope, ties, permissions, recent and consumed entries, actual public story and opinion turns, node eligibility and stale context controls.
