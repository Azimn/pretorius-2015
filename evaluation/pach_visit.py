"""Run the PACH pilot interactively or replay identical cases across comparison arms."""
import argparse
import json
from pathlib import Path
import sys
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from native_bridge import volley
from pach import Individual, MODES, Ollama, Visit
from pach_composed import COMPOSED_MODES, ComposedVisit
from pach_continuity import CONTINUITY_MODE, ContinuityVisit
from pach_character import CHARACTER_MODE, CharacterVisit
from pach_gambit import GAMBIT_MODE, GambitVisit
from pach_legacy import LEGACY_MODE, LegacyVisit
from pach_integrated import OFFLINE, IntegratedVisit
from pach_ordinary import ORDINARY, OrdinaryVisit
from pach_habits import HABITS, HabitVisit
from pach_observation import OBSERVATION, ObservationVisit
from pach_reference import REFERENCE, ReferenceVisit
from pach_individual import INDIVIDUAL, IndividualVisit
from pach_film_opinions import FILM_OPINIONS, FilmOpinionVisit
from pach_opinions500 import OPINIONS500, OpinionBankVisit, VERSATILE, VersatileOpinionVisit
from pach_private_life import PRIVATE_LIFE, PrivateLifeVisit
from pach_unified import UNIFIED, UnifiedConversationVisit, CONVERSATION_ACCESS, ConversationAccessVisit, INITIATIVE, InitiativeVisit, NARRATIVE, NarrativeVisit, RECOLLECTION, RecollectionVisit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=MODES + COMPOSED_MODES + (CONTINUITY_MODE, CHARACTER_MODE, GAMBIT_MODE, LEGACY_MODE, OFFLINE, ORDINARY, HABITS, OBSERVATION, REFERENCE, INDIVIDUAL, FILM_OPINIONS, OPINIONS500, VERSATILE, PRIVATE_LIFE, UNIFIED, CONVERSATION_ACCESS, INITIATIVE, NARRATIVE, RECOLLECTION), default=CONVERSATION_ACCESS, help="Default: newcomer conversational access candidate; other modes remain research controls.")
    parser.add_argument("--model", default="gemma2:2b")
    parser.add_argument("--model-port", type=int, default=11434)
    parser.add_argument("--native-port", type=int, default=1025)
    parser.add_argument("--cases", type=Path, help="JSON object mapping case IDs to visitor-turn lists")
    parser.add_argument("--visitor", default="visitor")
    parser.add_argument("--output", required=True, type=Path, help="New raw JSONL file (contains conversation text)")
    args = parser.parse_args()
    generator = Ollama(args.model, args.model_port) if args.mode in ("model", "retrieval", "hybrid", "hybrid-composed", CONTINUITY_MODE, CHARACTER_MODE, GAMBIT_MODE, LEGACY_MODE) else None
    cases = json.loads(args.cases.read_text()) if args.cases else {args.visitor: iter(lambda: input("Visitor: "), "/quit")}
    with args.output.open("x", encoding="utf-8") as out:
        for visitor, turns in cases.items():
            user = "pach" + uuid4().hex
            native = None
            if args.mode == "native":
                opening = volley(args.native_port, user, "pretoriusref", "")
                if not args.cases:
                    print("Pretorius:", opening, flush=True)
                def native(q):
                    return volley(args.native_port, user, "pretoriusref", q)
            visit_class = (LegacyVisit if args.mode == LEGACY_MODE else
                           GambitVisit if args.mode == GAMBIT_MODE else
                           CharacterVisit if args.mode == CHARACTER_MODE else
                           ContinuityVisit if args.mode == CONTINUITY_MODE else
                           ComposedVisit if args.mode in COMPOSED_MODES else Visit)
            visit = (RecollectionVisit(Individual(), visitor) if args.mode == RECOLLECTION else
                     NarrativeVisit(Individual(), visitor) if args.mode == NARRATIVE else
                     InitiativeVisit(Individual(), visitor) if args.mode == INITIATIVE else
                     ConversationAccessVisit(Individual(), visitor) if args.mode == CONVERSATION_ACCESS else
                     UnifiedConversationVisit(Individual(), visitor) if args.mode == UNIFIED else
                     PrivateLifeVisit(Individual(), visitor) if args.mode == PRIVATE_LIFE else
                     VersatileOpinionVisit(Individual(), visitor) if args.mode == VERSATILE else
                     OpinionBankVisit(Individual(), visitor) if args.mode == OPINIONS500 else
                     FilmOpinionVisit(Individual(), visitor) if args.mode == FILM_OPINIONS else
                     IndividualVisit(Individual(), visitor) if args.mode == INDIVIDUAL else
                     ReferenceVisit(Individual(), visitor) if args.mode == REFERENCE else
                     ObservationVisit(Individual(), visitor) if args.mode == OBSERVATION else
                     HabitVisit(Individual(), visitor) if args.mode == HABITS else
                     OrdinaryVisit(Individual(), visitor) if args.mode == ORDINARY else
                     IntegratedVisit(Individual(), visitor, OFFLINE) if args.mode == OFFLINE else
                     visit_class(Individual(), visitor, args.mode, generator, native))
            try:
                for q in turns:
                    if not q.strip():
                        continue
                    reply, trace = visit.turn(q)
                    row = {"visitor": visitor, "mode": args.mode, "turn": len(visit.history),
                           "input": q, "reply": reply, "trace": trace}
                    out.write(json.dumps(row, ensure_ascii=False) + "\n")
                    out.flush()
                    if not args.cases:
                        print("Pretorius:", reply, flush=True)
            except (EOFError, KeyboardInterrupt):
                break


if __name__ == "__main__":
    main()
