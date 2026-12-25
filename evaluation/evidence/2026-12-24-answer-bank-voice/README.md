# Answer-bank voice editorial pass

Baseline: 5980c13306c5decf41843d92abac0a1d10073435. This is an editorial
increment to the offline default conversation runtime, not a new personality
model or a mature fidelity qualification.

The entire frozen 2,467-utterance index was mechanically screened, alongside
2,043 active JSON speech fields, 682 current opinion/rejoinder entries and
1,228 probable Python speech literals. Counts overlap: these are screening
units, not distinct runtime answers. Run
`python evaluation/answer_bank_voice_audit.py --rows` for every stable
source locator, text digest and flag. An unflagged line is not a human
approval. Computed and packed Python speech, alternate runtime changes since
the archive, and other indirect text are not exhaustively enumerated.

The screening detects obvious assistant diction, generic repairs, recurring
formal openings and excessively long turns. The repeated openings are
editorial prompts, not prohibited expressions; they are often appropriate to
Pretorius. No global substitutions were made. The historical archive and its
pinned source blobs remain intact.

The manually revised active bank contains 27 social speech fields (including
one reason), five public graph introductions, and an additional direct
trust-question surface. The editorial criteria are period-compatible diction,
dry wit, direct responsive turns, modesty about unknown facts, and restraint
around distress or criticism. Human conversation does not require a witticism
at every turn. The revisions preserve topic IDs, context gates, narrative
events, and private access boundaries. No new personal memories are asserted.

The preserved matched replay (16 turns across six fresh visits) records
nine changes and one fewer generic repair, with zero model calls throughout.
The updated wording is executable rather than a separate personality
description. Tests exercise social repair, trust and its immediate
follow-through, reasoning about life, all five edited graph access points,
and archive screening coverage.

Known limitations: the generic repair route remains for genuinely unsupported
subjects, the audit is heuristic and does not establish speech quality or
period accuracy, and no independent reviewer or audio performance has been
obtained. The whole archive is machine-screened; only the selected active
speech fields are individually edited here.
