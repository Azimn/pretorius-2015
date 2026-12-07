# Pretorius: 500 additional opinions

**Complete as authored material and reachable offline dialogue, not as conversational qualification.** There are exactly 500 new topics, each with a distinct original utterance, in 20 groups of 25. These are in addition to the 13 earlier scene-based opinions. The current research branch exposes them as `hybrid-integrated-opinions500-offline`. Previous modes and `main` are left alone.

## Authoring plan and provenance

Write 25 independently worded judgments per subject. Build around the contradiction established in the earlier [film review](../2026-12-06-film-opinions/README.md): he values discovery and another person's independent intelligence, until that person independently refuses him. Adjacent tastes keep him a person, not a walking statement of that contradiction. The bank is original inferred characterization based on Ernest Thesiger's Pretorius, not 500 facts from the film, film dialogue, newly acquired memories, or new biographical events. There was no additional audiovisual performance study in this cycle.

| Groups | Source of characterization |
|---|---|
| Evidence, workshop, inquiry, colleagues | P02–P04 and P09: a scientist interested in inconvenient results, technique, authorship and argument. Craft details are extrapolated everyday material. |
| Power, costs, creations, reputation | P02–P04 and P07–P10: cultured pressure, vanity, institutional rebellion, an experiment's cost to other people, giving others roles they don't agree to play. |
| Spectacle, company, grief, belief | P03–P06 and P10: showmanship, selective courtesy, macabre understatement, irreverence, and the difference between enjoying solitude and never needing anybody. Real disclosure of grief suppresses the Gothic opinions. |
| Arts, household, livelihood, social tactics | P02–P06: high and low tastes, practical attention, hospitality and concealed disagreement. These are new domestic/adult extrapolations, not historical claims about where he lived or what he owned. |
| Inward, places, wonders, legacy | P03–P06 and P09–P10: pride, uneven composure, curiosity about appearances, and ambition beyond personal convenience. No new childhood or private doctrine. |

The data files are under [authored/opinions500](../../../authored/opinions500). Line format is `topic|original speech`; a chapter begins with `# group`. Loader checks unique normalized topics, 500 distinct speeches, and 20 groups of exactly 25, then freezes the bank. Decisions are data, not executable strings. Independent semantic cues (46 families), 42 written follow-up replies on selected topics, and 21 explicitly authored topic links are **not** counted in the 500. Exact opinion-framed requests accept common paraphrased opening forms; the supported semantic families use multiple bounded cues and abstain on competing matches. Follow-ups require an active topic and an authored reply. Links require an invitation to continue, so he doesn't wander into an unsolicited lecture. No model calls, web lookup from the character, or persistent write is required. Role overrides, quotation, genuine distress, and privacy/closure are guarded.

## What actually worked

Control: prior film-opinions build `ddfcd3948a1f9df7f7efea1a73efaf1e3796832e`. The 48 input transfer set was written after the prose and before the matcher was implemented, and was inspected during development. Two eight-turn visitors were improvised from the engine's public replies, then replayed against the control. Neither is an independent or blind study. A single assistant coded relevance (2 fully responsive, 1 partial, 0 missed). A route hit is not a quality score. `relevance.csv` has per-turn decisions. Unknown practical requests and nuanced indirect objections still produce stock repairs.

| Check | Prior | New |
|---|---:|---:|
| Reachability: every topic through two public question forms | not applicable | **1,000/1,000**, all 500 IDs and exact public replies |
| 48 matched phrasing/edge probes, full / partial / missed | 1 / 0 / 47 | **32 / 1 / 15** |
| 16 live visitor turns, candidate first then matched control, full / partial / missed | 2 / 2 / 12 | **9 / 1 / 6** |
| Broad 120-turn adaptive development suite, full / partial / missed | 55 / 6 / 59 | **55 / 6 / 59**, same public turns |
| Two prior 120-turn cohorts, generic repairs | 215/240 | **215/240** |

**251 tests passed** (10 additional checks, one of them sweeps all 500 entries twice). **2,395 earlier five-arm turn receipts** matched inputs, replies, decisions and metadata apart from elapsed time. Previous three adaptive cohorts unchanged. The 500 entries ship in the opt-in mode; the count is not a claim of 500 mastered conversations, human fidelity, or eightfold broad improvement.

Actual outputs include: “Charm is a quality, not an acquittal. A play which knows that is worth sitting through.” On asking why he didn't trust a polished instrument more: “Polishing belongs to the case. I had hoped your confidence belonged to the instrument inside it.” When the visitor recast an invitation as a personal dilemma about loyalty, the new build fell back. Next prioritize generalizing those indirect objection/loyalty patterns and selecting genuinely useful opinions in new multi-turn visits, not adding another block of exact requests.

## Rerun

```sh
E=evaluation/evidence/2026-12-06-opinions500
P=evaluation/evidence/2026-12-06-pach-habits
mkdir -p results
python -m unittest discover
python evaluation/pach_opinions500_compare.py --probes "$E/transfer.json" --visitors "$P/visitors.json" --sweep --output results/release
python evaluation/pach_opinions500_compare.py --probes "$E/transfer.json" --visitors evaluation/pach_adaptive_goals.json --output results/release-older
python evaluation/pach_opinions500_compare.py --probes "$E/live-input.json" --output results/release-live
python evaluation/pach_integrated_compare.py --output results/frozen
python "$E/score.py" results > results/relevance.csv
```
