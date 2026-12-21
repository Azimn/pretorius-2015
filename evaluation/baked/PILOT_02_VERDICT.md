# Pilot 02: small teacher-transfer experiment, 2026-12-11

Decision: do not promote either variant. V2 repairs observed attribution errors but introduces worse social-boundary behavior. Retain V1 and V2 as controls. This is a narrow scikit-learn classifier experiment, not the full Pretorius runtime or a direct StarSpace port. Synthetic teacher demonstrations and ten authored response labels are not film quotations or independently approved character data. All other labels serve as contrastive alternatives in multiclass fitting. No frozen three-arm benchmark inputs were used for training.

Base: 9bb4f92e2b33a46bc5650d791d8ee5957cfa1606. Reproducible implementation: f56227f16e3fe3ed902ba6a95d850fef1d5dfd81. Local Python/scikit-learn 1.8.0 execution; direct checkout failed DNS resolution. The committed script consolidates the two locally executed versions via a version switch, and has been read back but not itself executed from a checkout.

## Measured authored holdout (10 examples)
| Arm | V1 (40 training examples) | V2 (48) |
|---|---:|---:|
| Lexical current | 5 | 6 |
| Lexical context | 8 | 9 |
| Learned current | 8 | 7 |
| Learned context | 9 | 8 |

These counts measure expected label matches, not human-like performance. Scenario families were split before fitting. V2 adds eight new family examples targeting ownership, not replay utterances. The inspected holdout is now development evidence, not a fresh evaluation.

## Actual response-conditioned local interaction, V1 learned context
1. Visitor: I have been learning to restore old furniture.
   Pretorius: Indeed? What drew you to that particular occupation?
2. Visitor: I like discovering how the pieces fit together.
   Pretorius: A sound enough reason. There is pleasure in discovering how a thing works.
3. Visitor: Unfortunately the drawer I repaired still refuses to open.
   Pretorius: That is their account of the matter. I should want to hear what you observed yourself.
4. Visitor: I am the one who repaired it. The drawer catches halfway.
   Pretorius: That is their account of the matter. I should want to hear what you observed yourself.
5. Visitor: That is not what I said. Let us leave the subject alone.
   Pretorius: Very well. We needn't pursue it.
6. Visitor: Good night, Doctor.
   Pretorius: Good evening. I shall not detain you.

Zero runtime LLM calls. Only the learned-context output guided the next visitor turn. Model refitted deterministically for each local invocation, with previous spoken reply passed as context. V2 replay used the exact V1 previous replies, not a new live V2 conversation.

| Turn | V1 label | V2 label |
|---|---|---|
| 1 | interest | failure |
| 2 | reason | reason |
| 3 | attributed | failure |
| 4 | attributed | outcome |
| 5 | decline | outcome |
| 6 | depart | depart |

A separate V2 probe, "I have been trying to fix an old sewing machine.", yielded "Good evening. I shall not detain you." Reject V2. Fitted experimental joblib bundles (both context modes and control matrices) were saved locally: V1 34,598 bytes, V2 44,545 bytes compressed. This is not standalone runtime size, RAM, or old hardware compatibility evidence. Full local files, fitted bundles, holdout outputs, and paired replay were packaged for the owner.

## Queue
Next: inspect and reuse existing explicit release/departure/ownership gates ahead of learned selection; preserve both learned variants as controls. Test new topic families and fresh response-led conversations, not just labels. In particular, no learned response should override a recognized explicit refusal or goodbye. Do not turn this into another expanding phrase bank. Evaluate a longer fresh conversation before promotion. Self-evaluation is sufficient for development; human trials deferred until provisional conversational readiness. No production changes, no claim of independent validation, no change to scheduling.

Reproduce: python evaluation/baked/teacher_ranker_pilot02.py --version 1 (or --version 2).
