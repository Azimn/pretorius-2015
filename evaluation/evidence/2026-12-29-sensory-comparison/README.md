# Sensory comparison, preference, and evidence

Scheduled Dec 29, 2026, 02:10 CT. Baseline b6f0d139e77ff583abe2ba014f8aed19a735cda7. Opt-in offline Python Expression donor; no production or MINIMUS change.

In four actual previous adaptive visits the visitor offered a tentative comparison of tea in china and earthenware, and got generic interrogations. We reuse the earlier sensory-report and controlled-observation design as a single reusable adjacent-turn lifecycle over three bounded domains (cups/taste, paper/ink colour, rooms/voice clarity). Ask about a relevant comparison, retain the visitor's report as testimony, then acknowledge an unmeasured result without claiming a causal fact. A visitor's preference is distinct from evidence of a sensory difference.

## Donor and period source

- [Mill, A System of Logic, 1843, Book III](https://www.gutenberg.org/files/26495/26495-h/26495-h.html): isolate relevant differences in experimental comparisons rather than assigning causation from a single impression. This motivates holding temperature, lighting or speaker distance comparable. No claim that Pretorius read Mill, no imported speech or claims about physical test outcomes.
- [Wilcox & Wilcox, Suzette, 2011](https://github.com/ChatScript/ChatScript/blob/master/WIKI/PAPERS/Suzette-The-Most-Human-Computer.md): re-reviewed the examples distinguishing contextually appropriate replies, bare yes/no, semantic patterns and overbroad wildcard matching. Use an exchange-specific question and bounded rejoinder; no lifted script. [ChatScript source header license](https://github.com/ChatScript/ChatScript/blob/master/SRC/tokenSystem.h) is permissive; no donor code used.
- [RFC 439, recorded PARRY/DOCTOR dialogue, Sept 18 1972](https://www.rfc-editor.org/info/rfc439/): re-reviewed the repetitive questioning and failed topic closure; avoid universal interrogation or importing pathological characterization. No transcript copied. No new film claim.

## Mechanism

`comparison_move(raw, domain, stage)` recognizes a complete comparison plus explicit uncertainty or one immediately adjacent domain-specific report, preference, or unmeasured outcome. `SensoryComparisonVisit` only replaces an otherwise unhandled repair; parent substantive routes always win. One-use receipt binds actor, turn and delivered reply. Wrong-domain and wrong-stage reports expire the receipt, as do topic pivots. No invented causal result, durable fact, physical action, or commitment. A possible native port would use the same bounded typed slots and acknowledge actual delivery before accepting a related result. Avoid treating the test-only Python state as native integration.

## Executed experiments

Frozen CLI fixture: 13 visits, 29 turns per arm. Eighteen otherwise generic repairs replaced, nine normalized rows identical; two generic repair strings rotate after wrong-domain/expiry controls, without stale custody. The unbound, quote, question, compound, negated and cross-domain cases do not activate unqualified responses. Ordinary opinion and reason routes remain preserved.

Four fresh author-aware response-contingent visits, 16 turns per arm. Three compositional variants activate comparison sequences, nine new routes; one opening outside the grammar remains unsupported. Generic repair routes 8 to 2. Inputs differ after response; not independent human rating.

Replayed both 120-turn adaptive cohorts: 99 to 87 generic repair-pattern matches across 240 turns; 226 identical normalized rows, no model calls or meta-pattern matches in either arm. Four tea exchanges move from repeated repair to matching control and an explicit unmeasured report. Two subsequent voluntary tea closures still get generic repair. No broad quality, human or film fidelity claim. Next investigate closure after the unmeasured result and a genuinely distinct ordinary topic, without converting experimental curiosity into a universal interrogation.

## Reproduce

```sh
p=evaluation/evidence/2026-12-29-sensory-comparison
(cd "$p"; sha256sum -c freeze.sha256)
python evaluation/pach_visit.py --mode hybrid-integrated-privacy-closure-offline --cases "$p/cases.json" --output "$p/before.jsonl"
python evaluation/pach_visit.py --mode hybrid-integrated-sensory-comparison-offline --cases "$p/cases.json" --output "$p/after.jsonl"
python "$p/fresh.py" > "$p/fresh.jsonl"
python "$p/broad.py"
python "$p/replay_controls.py"
python -m unittest discover
```

Actual transcripts archived with xz compression. Standalone offline donor only. No release qualification.

Full unit regression: 693 passed in 207.920 seconds. Historical replay: 139,267 compatible earlier string-input turns identical; one structured referent probe excluded.
