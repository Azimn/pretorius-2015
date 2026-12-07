# Pretorius 2015: Old chatbot donor atlas

**What is new:** a file-level catalog of 19 snapshots/sub-banks (456 files) and a 24-turn, 13-arm offline screen. Four formerly overlooked early-2000s Chatbot::Alpha personalities and a checksum-verified 2002 Anna release were actually run. 28 original adaptation cards tie source techniques to specific Pretorius visitor situations and rejection conditions. These are a queue, not shipped Pretorius rules. No engine behavior changed.

## Start here

| Source | Inventory slice | Use for Pretorius | Status and caveat |
|---|---:|---|---|
| [AiChaos Leviathan: Standard, Cody, Casey, Chaos](https://github.com/aichaos/graveyard/tree/b1e58d4b12cecf599a677b0ce31e18ff715526de/Leviathan/replies/alpha) | **2,030** Alpha trigger declarations together | Prior-exchange holders; short social rejoinders; friendly exchanges; outgoing redirects. Start with Standard/Cody before Casey/Chaos. | Original local Perl engine, four data-only arms, with embedded Perl records omitted and no historical messenger/profile layer. GPL-2 per archive README. |
| [Anna 0.7.0](https://sourceforge.net/projects/annabot/files/) | **22,548** category occurrences, including lexical estimates for 3 malformed files | Person-first small talk, occupation and hobby threads, distinct handling of short reply forms. Source inspection of `topics.aiml` gives usable designs even though that file did not load. | Verified archive SHA-256 `9ad59dc97dc0f871dc48ae2bbdebecaebd02c5f48fa4412bb053af00abf5f1be`. Included GPL-2 license. Executed compatible subset only. |
| [ALICE2 and S.U.P.E.R.](https://github.com/mattdanbrown/program-ab/tree/bc0e6ad87f1f3395c54c2668869b14243d0e3a1e/bots) | **8,358** and **4,902** category occurrences | Normalize variations into one purpose; key brief replies to the preceding output; separate general tone from decisions. | Same AIML lineage, not independent coverage; compatible subsets on pyaiml21, not Program AB. Brain file headers identify ALICE AI Foundation and LGPL terms. |
| [AiChaos Juggernaut: ChaosML Cody and Standard](https://github.com/aichaos/graveyard/tree/b1e58d4b12cecf599a677b0ce31e18ff715526de/Juggernaut/replies/cml) | **427** categories across two banks | Compact courtesy, greeting and social exchange patterns. | Source-only. Their 53 files are byte-identical to the Leviathan ChaosML copies; don't count twice. Not the Alpha personality files. |
| [ELIZA / DOCTOR](https://github.com/critical-code-studies/ELIZA/tree/9831b35511b59bf9ba0bc9f1a468613a1fbbd12a) | Standalone small historical control, outside the 19-bank count | Mechanism for ranking meaningful words ahead of fallback, and a useful negative control for over-reflection. | Ran the repository's Hay reconstruction of CACM DOCTOR, not an original CTSS binary. Repo GPL-3; embedded engine identifies its upstream CC0 release. Do not infer permissions from engine to every archival asset. |
| [Aiden](https://github.com/aichaos/aiden/tree/6921d4786fe5fc484da319e46496c4608ebe9952) | **95** triggers; 10 previous-response declarations | Greetings and reset/escape from multi-turn scripts. | CC BY-SA 4.0. Prior project donor; partial offline arm excluded 3 syntax-incompatible files, including the opening interview and its exit behavior. Treat those as source-only, not as executed. Archive has a separate 26-trigger early Aiden. |
| [A.L.I.C.E. 1.x](https://github.com/drwallace/aiml-en-us-foundation-alice/tree/06bf75be7749424de9a3239958cca8e3fe2340eb) and [converted Alpha Alice](https://github.com/aichaos/graveyard/tree/b1e58d4b12cecf599a677b0ce31e18ff715526de/Leviathan/replies/alpha/Alice) | **99,524** and **22,721** declarations | Large normalization and pattern-family references, not a batch of new Pretorius topics. | Inventory only. Original AIML files specify GPL; separate Alpha conversion, not independent lineage. |
| [Rosie](https://github.com/pandorabots/rosie/tree/d3a63bdcd30851453936774f45f64b244306a38c) | **12,394** categories | Previous-reply context and reductions. | ALICE-derived baseline, already used in Pretorius research; not Wilcox's Rose. Executed compatible subset. Root GPL-3, inspect individual notices. |
| [Square Bear / Free-AIML](https://github.com/pandorabots/Free-AIML/tree/d03bc8c54f217187b7b373a6f87819afe620cee0) and [AIML_Sets mirror](https://github.com/hosford42/AIML_Sets/tree/3bc8a27f7cd31599916138f579ebc694a67f36af) | **8,258** / **8,008** categories | Special-purpose modules and constrained games, not a backbone for everyday talk. | Not the full Mitsuku/Kuki competition brain. Mirror inventory only and overlaps upstream. Free-AIML root MIT, but some files have their own GPL headers. Running the add-ons alone produced no useful response on these 24 probes. |

Next research sources, **not runnable banks verified here**: [Michael Mauldin's Julia source-era paper and contest writeup](https://www.lazytoad.com/lti/pub/aaai94.html) and [author-hosted Julia logs](https://www.lazytoad.com/lti/julia/) for word choice and grounded context in a MUD; [TADS 3 author examples](https://www.tads.org/howto/t3conv.htm) for a named conversation state with interruption, expiry and resolution; [Emily Short's NPC initiative examples](https://emshort.blog/2009/07/22/modeling-conversation-flow-types-of-npc-initiative/) for pacing. No claim that the complete proprietary competition bots were obtained. Do not use third-party programs that learn from unreviewed visitors as unfiltered dialogue donors.

**Count discipline:** 189,871 raw category/trigger occurrences, before duplicate removal or license and import qualification. This is neither a count of unique intents nor executable Pretorius rules. File counts include mirrored data and libraries. AIML context counts count direct prior-output `that` elements; Alpha uses its own conversation holder marker, not the same semantics. AIML load eligibility excludes embedded/nested categories outside top-level/direct topics; Anna's broken files are counted lexically only and explicitly marked. A loaded category count is not a count of unique matcher keys. See `inventory.csv` for each file and pin.

## What the screen revealed

Three authored scripts, 8 turns per scenario, each reused on all arms. This is a fixed diagnostic with two joke-setup turns, not an adaptive 120-turn visitor test, historical fidelity check, human study, or rank of general intelligence. Fresh state for each script.

- **Alpha Standard and Cody** both gave a fitting two-step joke rejoinder, then treated the visitor's unrelated question about the door as the punchline. This reproduces a falsifiable transfer case: allow the short follow-up; don't let it preempt an explicit new request. Standard, Cody, Casey and Chaos produced 18, 12, 14 and 14 explicit matcher misses respectively; other outputs sometimes misfired. Casey bound a stated favorite subject but did not recognize the correction. Its state marker in the output is not proof that the omitted messenger/profile wrapper would persist or repair it.
- **Anna** gave a fitting greeting and thanks, sometimes picked up on an ordinary disclosure, but answered a report about a sister being tired with an unrelated age question and failed to repair the visitor's changed subject preference. Its rendered replies do not justify merging its general wildcard bank.
- **ALICE2, S.U.P.E.R., and Rosie** fit the opening turns of the joke but did not resolve correction of the visitor's prior preference, the named pointer retraction, the request for a chair, or the change-of-subject closure. Surface variation did not make these answers relevant.
- **ELIZA** often found the right family or first-person keyword, but recast the concrete permission request as reflection rather than answering it. Aiden's compatible subset frequently stalled or changed topic; no claim about its full original behavior.
- **Pretorius controls:** the pinned integrated and integrated-ordinary modes both returned **23/24 generic repairs**, plus the one greeting. Zero language-model calls on both. Donor arms also used no inference. This series exposes an undercovered class and is not used to claim an improvement.

### Runtime receipts

| AIML snapshot | Inventory | Outside supported placement | Malformed-file estimated occurrences | Blocked by offline guard | Other incompatibilities | Accepted by the local matcher |
|---|---:|---:|---:|---:|---:|---:|
| Anna | 22,548 | 0 | 3,793 | 1 | 9 | 18,745 |
| ALICE2 | 8,358 | 242 | 0 | 677 | 401 | 7,038 |
| S.U.P.E.R. | 4,902 | 56 | 0 | 644 | 45 | 4,157 |
| Rosie | 12,394 | 236 | 0 | 58 | 10 | 12,090 |
| Free-AIML | 8,258 | 11 | 0 | 9 | 1 | 8,237 |

**312 observed turns:** 11 donor configurations × 24 and two Pretorius configurations × 24. `receipts.csv` records per-turn input, status, route if available, and SHA-256 of actual output, without redistributing the donor dialogue. A rendered reply, even a unique reply, is not a quality pass.

## What to transplant first

1. **Multi-turn social habits:** use the Alpha holders for cooperation, consent to hear a story, accepting or declining an offer. Require a compatible conversational act, a small expiry window, and a direct-question escape. Let an explicit change of subject close it.
2. **Short answers but only in context:** use ALICE2/Anna as technique donors for confirmation, correction and phrase normalization, keeping negation, subject and speaker intact. Backchannels don't prove agreement with a proposition. Start with gentle correction, practical requests and personal disclosures, not a longer personality questionnaire.
3. **Small topical repertoires:** write original conversation for a visitor's occupation or concern using one earned, specific question. Use family-specific positive probes and contrastive negatives in `authoring-queue.tsv`. A viewed source file or passed spelling variant is not an accepted adaptation. First test a wider batch on authored positives, adversarial paraphrases, and uninterrupted/interrupting pairs; then test against genuinely new adaptive visitors with voice and relevance scored separately.

Never copy the donor's modern identity, jokes, biography, or catch-all chatter into Pretorius. Keep inherited assets separate until applicable licenses and provenance are checked. This package ships no rule bank, translations of donor outputs, or third-party runtime.

## Rerun

Obtain separate local source checkouts as named by `inventory.py`, using the pins above and in `inventory.csv`. Download and verify Anna before extraction into `sources/Anna`. Other pins: Python RiveScript `a28deb389d88c2a3f988dd93e15a04c0e536704e`; Pretorius published control `228580149dab3a6fa2c95d72e35f062beb3278ad`. Results were produced with Python 3.12.16, pyaiml21 1.0.1.post2, six 1.17.0, Perl 5.40.1 and Node 24.22.3. Always run old interpreters locally against reviewed data without services, network-capable actions, or real visitor data.

From a directory containing the scripts and neighboring `sources/`, write these into a new `runs/` directory:

```sh
mkdir runs
python inventory.py sources > inventory.csv
for b in standard cody casey chaos; do
  PERL_HASH_SEED=217 PERL_PERTURB_KEYS=0 perl -I sources/graveyard/Leviathan/lib alpha.pl sources/graveyard/Leviathan/replies/alpha/"$b" probes.json > runs/alpha-"$b".jsonl
done
node eliza.cjs "$(realpath sources/ELIZA/assets/eliza-hay.js)" probes.json > runs/eliza.jsonl
PYTHONPATH=sources/rivescript-python python rive.py sources/aiden probes.json > runs/aiden-live.jsonl
PYTHONHASHSEED=217 python aiml.py sources/Anna/anna_brain probes.json > runs/aiml-anna.jsonl
PYTHONHASHSEED=217 python aiml.py sources/program-ab/bots/alice2 probes.json > runs/aiml-alice2.jsonl
PYTHONHASHSEED=217 python aiml.py sources/program-ab/bots/super probes.json > runs/aiml-super.jsonl
PYTHONHASHSEED=217 python aiml.py sources/rosie probes.json > runs/aiml-rosie.jsonl
PYTHONHASHSEED=217 python aiml.py sources/Free-AIML probes.json > runs/aiml-free.jsonl
for mode in hybrid-integrated-offline hybrid-integrated-ordinary-offline; do
  python "$PACH/evaluation/pach_visit.py" --mode "$mode" --cases probes.json --output runs/"$mode".jsonl
done
python receipts.py runs > receipts.csv
```

The old Alpha stream API issues warnings in a modern Perl (uninitialized filename and unset wildcard capture values), but all four arms returned 24 responses. RiveScript load exclusions are reported on stderr. pyaiml21 config and output can vary by dependencies and clock; use the checked-in hash receipts as observations, not universal golden outputs.
