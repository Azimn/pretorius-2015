# Ordinary choice objection: verified reason-to-challenge seam
2026-12-28 10:10 PM CT. Baseline 121208f0e825dd9fbbedb5e0e186d54e8a910aa8; isolated research/dot-pach-ordinary-dialogue-01. Main and native MINIMUS unchanged.

The prior full replay identified an ordinary visitor utterance, "But he offered him a choice.", that missed the existing coercion challenge even after Pretorius had actually delivered his own reason. Both this challenge and the invited criterion became generic repairs. This is a surface recognition omission, not an absence of cognition or canon. The existing original authored reply and criterion are unchanged. The earlier reviewed Suzette topic/rejoinder mechanism ([public design paper](https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md)) is retained: bind a response to the specific active conversational node. No borrowed dialogue, new period assertion, or claim of audiovisual review.

Implementation: default OpinionChallengeVisit._challenge_for calls the earlier exact function unchanged. The new opt-in CoercionChallengeVisit adds a narrow full standalone clause entrance for a choice objection, only to the existing genteel coercion topic. It inherits actor-local actual-reason receipt, one-turn lifetime, otherwise-unhandled zero-call repair requirement and history replacement. No assent, verified observation, commitment, or durable preference is inferred. The existing evidence criterion sees the genuine challenge receipt. For native Expression, reuse the bounded phrase recognizer and the protected actor/topic/turn binding, not a global pronoun or choice detector.

Frozen matched trial: 26 visits, 92 turns per arm, all 15 previously missed challenge forms recovered, all 15 immediately invited criteria recovered, 62 unchanged rows, including all 11 control visits (quoted, negated, question, compound, irrelevant alternative, old form, expired/repeat, wrong topic, no reason). All 92 actual CLI outputs and normalized traces match; zero model calls. Five extra author-aware response-contingent visits: two previously covered forms reached original rejoinder and hypothetical example, two alternative phrasings remain unsupported, negative stayed unchanged. No new human, film, or broad adaptive qualification.

Example: "But he offered him a choice." -> "Did he? I should like to see what happened when the other gentleman chose the less agreeable alternative." He then answers the request for a criterion rather than treating the claim itself as proven.

Commands:
```sh
p=evaluation/evidence/2026-12-28-coercion-challenge
(cd "$p"; sha256sum -c freeze.sha256)
python "$p/replay.py" baseline > "$p/before.jsonl"
python "$p/replay.py" candidate > "$p/after.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-coercion-challenge-offline --cases "$p/cases.json" --output "$p/cli.jsonl"
python "$p/fresh.py" > "$p/fresh.jsonl"
python "$p/compare.py"
python "$p/replay_controls.py"
python -m unittest discover
```
Raw jsonl logs are xz-compressed in the archive; restore with xz -dk. This is bounded synthetic development evidence, not independent acceptance. Next: broaden actual adaptive visitor evaluation rather than trusting overlap in the authored finite phrase bank.

Full test suite: 679 passes in 112.456 seconds. See `unittest.log`.
Historical replay: 138,747 compatible prior string-input turns were rerun in both modes; 138,727 identical replies and normalized traces, and exactly the 20 anticipated targeted changes (10 challenge, 10 criterion, all in the earlier ordinary-reason fixture). One incompatible structured fixture was excluded and is named in the raw metrics. No other changes.
