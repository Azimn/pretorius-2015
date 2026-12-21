# Painting topic regression, 2026-12-21

Exact remote baseline: 02d21217de6f522d75195180c52cb5f5d41ce993 on research/topic-switch-regression-20261220-2229. The earlier preference matcher only runs after a native repair, so the generic conversation-access art response preempted the authored painting card for "Are you fond of painting?". It then lost continuation ownership.

Recovered and tested the previously isolated painting-card donor, changing only the bounded full-match patterns of the existing authored public painting card. Existing native guards, source content, and delivered-thread custody are unchanged. No new claims, model, or dependency. The saved donor's frozen fixture and matched probe are included with current-baseline results, not its earlier scores.

Actual local runs on the exact baseline and candidate: original eight cases 7/8 to 8/8; expanded positive entry 4/10 to 10/10; complete two-detail continuation and exhaustion 3/8 to 8/8. Nineteen sequences, 110 delivered turns per arm, zero runtime model calls. The expanded test was red on the current baseline (six failing subcases) and green on the candidate. Full unittest discovery: 639 before, 642 after. All nine negative sequences are byte-equivalent as serialized records; release and switch controls preserve custody. No abandoned-clock restart. The first authored response describes drawing skill and does not explicitly assert enjoyment. This is a narrow regression fix, not independent human conversational qualification.

Reproduce from checkout with python evaluation/topic_switch_regression_20261220.py . and python -m unittest discover. Use the included matched.py with the baseline or candidate checkout path for paired raw traces. Exact-head CI is a separate verification step.
