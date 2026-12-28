# Evidence-question intent grammar, Dec 28 2026

Parent 91489bcaa6c863f404f268b98bc7ddd4265af8d9. Verified 642 exact source/fixture blobs before change. Offline opt-in CLI: hybrid-integrated-evidence-intent-offline. No native or main changes.

## Implemented

The earlier evidence threshold required three exact strings. New bounded grammar combines interrogative, modality, evidential noun, predicate and deictic referent, rather than appending exact sentences. It recognizes persuasion, requirement, credibility, missing evidence, method and inspection questions. Existing authored criteria are reused, with strict actor, immediate source-status, prior assessment, report and closure validation; no mutation of knowledge, opinion, world, assent or commitment. Prior mode remains intact. Refuses quoted, compound, negated and explicitly displaced questions. The underlying repair-only routing prevents takeover of independently handled turns. Grammar is ASCII English, limited in scope and neither a general parser nor a semantic model.

Behavioral donor: [TADS 3 GrammarProd](https://tads.org/t3doc/doc/sysman/gramprod.htm) separates grammar-based parsing from meaning, motivating independent intent classification and source binding. No donor code imported. Period reference: Faraday, Experimental Researches in Electricity, volume I (1839), [primary text](https://www.gutenberg.org/cache/epub/14986/pg14986-images.html), preface and First Series. Scientific observations and revisable interpretations are separate; the existing six criteria are original authored dialogue, not quotations. No audiovisual or independent character review conducted.

## Executed qualification

Frozen cases before implementation: 450 visits, 7,686 turns per arm, identical inputs, compared previous EvidenceThresholdVisit with new EvidenceIntentVisit; 7,686 CLI outputs independently matched candidate. Generic repairs 918 to 666; 252 replacements, including all 126 fresh predeclared paraphrase cases, all 108 known development cases and 18 first-repeat cases. 180 adversarial questions and 18 expired bindings did not route, and repeat receipt consumed once. 7,416 exact trace rows; 18 subsequent generic repairs changed wording, not counted as improvements. Both arms zero model calls. 625 full tests passed. 48,305 historical control rows exact; one non-dictionary fixture skipped. Tampered source, actor, closure, status rejected.

Post-implementation fixed transfer probes (no retuning): 36/48 positive routes versus 0/48 old mode, 0/36 negative routes in both. Unresolved variants: "What evidence would finally convince you?" and "Which observations would resolve this?" across all six topics. These are development results, not independently sampled held-out human conversations. Six adaptive visits, 108 turns/arm, 18 to 6 generic repairs, six actual grounded criterion replies. Adaptive response-dependent inputs differ, not matched effectiveness comparisons.

Example, formerly repair: visitor asks "What sort of evidence would persuade you?" after report about a discovery named for its sponsor. Doctor: "The observer's dated notes must connect the movement of the needle to its interpretation. The date of the payment is immaterial." If inspection was inconclusive, the answer instead asks for the missing observation. No claimed test or new finding.

## MINIMUS donor handoff

Call pach_evidence_intent.evidence_intent(text) to obtain a bounded intent label or None; intent_reply(text,topic,kind) returns existing topic criterion or None. In the real opt-in visit, upstream actor/source custody is mandatory. C99 Expression can implement small grammar productions and carry explicit evidence-kind and actor/receipt checks; do not interpret a matched question as new fact, permission, belief change or promise to investigate. Runtime and source selection verified in Python only. Native MINIMUS integration, independent character evaluation, 85% two fresh 120-turn trials and final promotion remain unqualified. Next: assess compositional source-status queries using same guard and post-implementation variants, then broader mixed-intent visits rather than endlessly adding narrow chain steps.

Raw matched and CLI JSONL: concatenate transcripts.zip.part-* into transcripts.zip; verify raw.sha256 after unzip. Adaptive trajectories separately archived, transfer final rows in transfer-results.json. 
