# Pilot 01 verdict, 2026-12-11

Decision: reject the current StarSpace and lexical implementations as conversational foundations. Retain them as experimental controls, not as production candidates.

Evidence: Actions run https://github.com/Azimn/pretorius-2015/actions/runs/48565706269, job 149219749948. All stages succeeded; 160 actual visitor turns (40 per arm). Source SHA256 bd8c2e33bd91a414d446a53184b1f6a266b5a9218bc03137d5fde9984da1aac7. 25,798 PersonaChat pairs; 25,190 distinct response candidates. No teacher-generated training data or Pretorius grounding.

| Arm | Turns | Distinct replies |
|---|---:|---:|
| Lexical current | 40 | 40 |
| Lexical history | 40 | 31 |
| Learned current | 40 | 40 |
| Learned history | 40 | 14 |

Current-turn learned model: 13,601,445 bytes. History model: 13,481,969 bytes. Reported child peak RSS approximately 142 MiB (cumulative child-process high-water measurement, not isolated inference RSS); lexical process peak 326,992 KiB. Cold-process latency includes startup. No target-hardware compatibility or resource qualification.

Failure example, history model, bread case: every one of ten responses was "i have never tried yoga . i do wear purple yoga pants at home though ." Current-turn model responded to "I tried making bread yesterday." with "vegan tacos are surely a thing ! i am fond of sleeping". Distinctness is not a relevance score. No independent human ratings collected.

Interpretation: a compact trained response ranker is feasible to build, but these learned associations do not establish conversational competence. Context concatenation and retrieval design may contribute to the collapse. These results do not disprove teacher distillation, which was not tested. Do not tune on the frozen benchmark.

Next bounded work: construct teacher demonstrations with independently authored scenario families, positive and negative candidate responses, character grounding, context, state and provenance. Reserve separate scenario families for holdout before fitting an existing learner. Compare against the current human-only baseline and a capable teacher. First demonstrate conversation quality; only then optimize runtime. Preserve all previous artifacts and production branches.
