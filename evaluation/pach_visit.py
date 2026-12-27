"""Run the PACH pilot interactively or replay identical cases across comparison arms."""
import argparse
import json
from pathlib import Path
import sys
from queue import Queue, Empty
from threading import Thread
from time import monotonic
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
from pach_evidence_return import EVIDENCE_RETURN, EvidenceReturnVisit
from pach_errand_reconsider import ERRAND_RECONSIDER, ErrandReconsiderVisit
from pach_sensory_inquiry import SENSORY_INQUIRY, SensoryInquiryVisit
from pach_sensory_followthrough import SENSORY_FOLLOWTHROUGH, SensoryFollowthroughVisit
from pach_acoustic_correction import ACOUSTIC_CORRECTION, AcousticCorrectionVisit
from pach_movement_ellipsis import MOVEMENT_ELLIPSIS, MovementEllipsisVisit
from pach_motivation import MOTIVATION, MotivationVisit
from pach_answer_followthrough import ANSWER_FOLLOWTHROUGH, AnswerFollowthroughVisit
from pach_reciprocal_interest import RECIPROCAL_INTEREST, ReciprocalInterestVisit
from pach_reciprocal_closure import RECIPROCAL_CLOSURE, ReciprocalClosureVisit
from pach_reciprocal_objection import RECIPROCAL_OBJECTION, ReciprocalObjectionVisit
from pach_topic_reentry import TOPIC_REENTRY, TopicReentryVisit
from pach_trade_motives import TRADE_MOTIVES, TradeMotiveVisit
from pach_trade_inquiry import TRADE_INQUIRY, TradeInquiryVisit, TRADE_INQUIRY_BRANCHES, TradeInquiryBranchesVisit
from pach_art_print_inquiry import ART_PRINT_INQUIRY, ArtPrintInquiryVisit
from pach_inquiry_paraphrase import INQUIRY_PARAPHRASE, InquiryParaphraseVisit
from pach_conditional_inquiry import CONDITIONAL_INQUIRY, ConditionalInquiryVisit
from pach_terminal_clarification import TERMINAL_CLARIFICATION, TerminalClarificationVisit
from pach_preference_pivot import PREFERENCE_PIVOT, PreferencePivotVisit
from pach_music_response import MUSIC_RESPONSE, MusicResponseVisit
from pach_music_reason import MUSIC_REASON, MusicReasonVisit
from pach_preference_general import PREFERENCE_GENERAL, PreferenceGeneralVisit
from pach_preference_phrasing import PREFERENCE_PHRASING, PreferencePhrasingVisit
from pach_concert import CONCERT, ConcertVisit
from pach_supper import SUPPER, SupperVisit
from pach_kindness import KINDNESS, KindnessVisit
from pach_social_obligation import SOCIAL_OBLIGATION, SocialObligationVisit
from pach_obligation_revision import OBLIGATION_REVISION, ObligationRevisionVisit
from pach_obligation_withdrawal import OBLIGATION_WITHDRAWAL, ObligationWithdrawalVisit
from pach_notice_phrasing import NOTICE_PHRASING, NoticePhrasingVisit
from pach_notice_correction import NOTICE_CORRECTION, NoticeCorrectionVisit
from pach_notice_channel import NOTICE_CHANNEL, NoticeChannelVisit
from pach_notice_messenger import NOTICE_MESSENGER, NoticeMessengerVisit
from pach_notice_servant import NOTICE_SERVANT, NoticeServantVisit
from pach_question_purpose import QUESTION_PURPOSE, QuestionPurposeVisit
from pach_mixed_motives import MIXED_MOTIVES, MixedMotivesVisit
from pach_contextual_motives import CONTEXTUAL_MOTIVES, ContextualMotivesVisit
from pach_answer_uncertainty import ANSWER_UNCERTAINTY, AnswerUncertaintyVisit
from pach_question_comprehension import QUESTION_COMPREHENSION, QuestionComprehensionVisit
from pach_documentary_evidence import DOCUMENTARY_EVIDENCE, DocumentaryEvidenceVisit
from pach_research_attribution import SCIENTIFIC_ATTRIBUTION, ScientificAttributionVisit
from pach_notice_correction_transfer import NOTICE_CORRECTION_TRANSFER, NoticeCorrectionTransferVisit
from pach_flattering_letter import FLATTERING_LETTER, FlatteringLetterVisit
from pach_overdue_loan import OVERDUE_LOAN, OverdueLoanVisit
from pach_trade_followthrough import TRADE_FOLLOWTHROUGH, TradeFollowthroughVisit
from pach_trade_reciprocal import TRADE_RECIPROCAL, TradeReciprocalVisit
from pach_motive_reciprocal import MOTIVE_RECIPROCAL, MotiveReciprocalVisit
from pach_material_limitation import MATERIAL_LIMITATION, MaterialLimitationVisit
from pach_objection_acknowledgment import OBJECTION_ACKNOWLEDGMENT, ObjectionAcknowledgmentVisit
from pach_missed_answer import MISSED_ANSWER, MissedAnswerVisit
from pach_question_return import QUESTION_RETURN, QuestionReturnVisit
from pach_label_evidence import LABEL_EVIDENCE, LabelEvidenceVisit
from pach_reflection_retrial_result import REFLECTION_RETRIAL_RESULT, ReflectionRetrialResultVisit
from pach_reflection_retrial import REFLECTION_RETRIAL, ReflectionRetrialVisit
from pach_reflection_objection import REFLECTION_OBJECTION, ReflectionObjectionVisit
from pach_position_return import POSITION_RETURN, PositionReturnVisit
from pach_position_loss import POSITION_LOSS, PositionLossVisit
from pach_knock_report import KNOCK_NEGATIVE, KNOCK_REPORT, KnockNegativeVisit, KnockReportVisit
from pach_ordinary_proposal import ORDINARY_PROPOSAL, VOCATIVE, OrdinaryProposalVisit, VocativeVisit

RESEARCH_VISITS = {
    CONTEXTUAL_MOTIVES: ContextualMotivesVisit,
    MIXED_MOTIVES: MixedMotivesVisit,
    ANSWER_UNCERTAINTY: AnswerUncertaintyVisit,
    QUESTION_COMPREHENSION: QuestionComprehensionVisit,
    QUESTION_PURPOSE: QuestionPurposeVisit,
    DOCUMENTARY_EVIDENCE: DocumentaryEvidenceVisit,
    SCIENTIFIC_ATTRIBUTION: ScientificAttributionVisit,
    NOTICE_SERVANT: NoticeServantVisit,
    NOTICE_MESSENGER: NoticeMessengerVisit,
    NOTICE_CHANNEL: NoticeChannelVisit,
    NOTICE_CORRECTION_TRANSFER: NoticeCorrectionTransferVisit,
    NOTICE_CORRECTION: NoticeCorrectionVisit,
    NOTICE_PHRASING: NoticePhrasingVisit,
    OBLIGATION_WITHDRAWAL: ObligationWithdrawalVisit,
    OBLIGATION_REVISION: ObligationRevisionVisit,
    SOCIAL_OBLIGATION: SocialObligationVisit,
    KINDNESS: KindnessVisit,
    SUPPER: SupperVisit,
    CONCERT: ConcertVisit,
    FLATTERING_LETTER: FlatteringLetterVisit,
    OVERDUE_LOAN: OverdueLoanVisit,
    PREFERENCE_PHRASING: PreferencePhrasingVisit,
    PREFERENCE_GENERAL: PreferenceGeneralVisit,
    MUSIC_REASON: MusicReasonVisit,
    MUSIC_RESPONSE: MusicResponseVisit,
    PREFERENCE_PIVOT: PreferencePivotVisit,
    TERMINAL_CLARIFICATION: TerminalClarificationVisit,
    CONDITIONAL_INQUIRY: ConditionalInquiryVisit,
    INQUIRY_PARAPHRASE: InquiryParaphraseVisit,
    ART_PRINT_INQUIRY: ArtPrintInquiryVisit,
    TRADE_INQUIRY_BRANCHES: TradeInquiryBranchesVisit,
    TRADE_INQUIRY: TradeInquiryVisit,
    TRADE_FOLLOWTHROUGH: TradeFollowthroughVisit,
    TRADE_RECIPROCAL: TradeReciprocalVisit,
    TRADE_MOTIVES: TradeMotiveVisit,
    MOTIVE_RECIPROCAL: MotiveReciprocalVisit,
    MATERIAL_LIMITATION: MaterialLimitationVisit,
    TOPIC_REENTRY: TopicReentryVisit,
    OBJECTION_ACKNOWLEDGMENT: ObjectionAcknowledgmentVisit,
    RECIPROCAL_OBJECTION: ReciprocalObjectionVisit,
    RECIPROCAL_CLOSURE: ReciprocalClosureVisit,
    RECIPROCAL_INTEREST: ReciprocalInterestVisit,
    ANSWER_FOLLOWTHROUGH: AnswerFollowthroughVisit,
    MOTIVATION: MotivationVisit,
    MISSED_ANSWER: MissedAnswerVisit,
    QUESTION_RETURN: QuestionReturnVisit,
    LABEL_EVIDENCE: LabelEvidenceVisit,
    REFLECTION_RETRIAL_RESULT: ReflectionRetrialResultVisit,
    REFLECTION_RETRIAL: ReflectionRetrialVisit,
    REFLECTION_OBJECTION: ReflectionObjectionVisit,
    POSITION_RETURN: PositionReturnVisit,
    POSITION_LOSS: PositionLossVisit,
    MOVEMENT_ELLIPSIS: MovementEllipsisVisit,
    KNOCK_NEGATIVE: KnockNegativeVisit,
    KNOCK_REPORT: KnockReportVisit,
    VOCATIVE: VocativeVisit,
    ORDINARY_PROPOSAL: OrdinaryProposalVisit,
    ACOUSTIC_CORRECTION: AcousticCorrectionVisit,
    SENSORY_FOLLOWTHROUGH: SensoryFollowthroughVisit,
    SENSORY_INQUIRY: SensoryInquiryVisit,
    ERRAND_RECONSIDER: ErrandReconsiderVisit,
    EVIDENCE_RETURN: EvidenceReturnVisit,
}

from pach_private_life import PRIVATE_LIFE, PrivateLifeVisit
from pach_unified import UNIFIED, UnifiedConversationVisit, CONVERSATION_ACCESS, ConversationAccessVisit, INITIATIVE, InitiativeVisit, NARRATIVE, NarrativeVisit, RECOLLECTION, RecollectionVisit
from pach_live_conversation import LiveConversation
from pach_partner_observation import PartnerLedger

def live_loop(visit, visitor, mode, out, idle_seconds, partner_state=None):
    session=LiveConversation(visit,idle_seconds,PartnerLedger(partner_state))
    pending=Queue()
    def read():
        try:
            for line in sys.stdin:
                pending.put(line.strip())
        finally:
            pending.put(None)
    Thread(target=read,daemon=True).start()
    def publish(event):
        if event is None:
            return
        row={"visitor":visitor,"mode":mode,"turn":len(visit.history),
             "event":event.kind,"input":event.input,"reply":event.speech,"trace":event.trace}
        out.write(json.dumps(row,ensure_ascii=False)+"\n")
        out.flush()
        if event.speech:
            print("Pretorius:",event.speech,flush=True)
    print("Visitor:",flush=True)
    while True:
        try:
            q=pending.get(timeout=min(1.0,idle_seconds))
        except Empty:
            publish(session.poll(monotonic()))
            continue
        if q is None or q=="/quit":
            return
        if q:
            publish(session.receive(q,monotonic()))
        print("Visitor:",flush=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=MODES + COMPOSED_MODES + (CONTINUITY_MODE, CHARACTER_MODE, GAMBIT_MODE, LEGACY_MODE, OFFLINE, ORDINARY, HABITS, OBSERVATION, REFERENCE, INDIVIDUAL, FILM_OPINIONS, OPINIONS500, VERSATILE, PRIVATE_LIFE, UNIFIED, CONVERSATION_ACCESS, INITIATIVE, NARRATIVE, RECOLLECTION) + tuple(RESEARCH_VISITS), default=RECOLLECTION, help="Default: consolidated offline recollection candidate; other modes remain research controls.")
    parser.add_argument("--model", default="gemma2:2b")
    parser.add_argument("--model-port", type=int, default=11434)
    parser.add_argument("--native-port", type=int, default=1025)
    parser.add_argument("--cases", type=Path, help="JSON object mapping case IDs to visitor-turn lists")
    parser.add_argument("--visitor", default="visitor")
    parser.add_argument("--output", required=True, type=Path, help="New raw JSONL file (contains conversation text)")
    parser.add_argument("--idle-seconds", type=float, default=45.0, help="Live candidate initiative interval; fixed case replays do not use timers.")
    parser.add_argument("--partner-state", type=Path, help="Optional local partner-observation JSON ledger for live visits.")
    args = parser.parse_args()
    if args.idle_seconds<=0:
        parser.error("--idle-seconds must be positive")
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
                     RESEARCH_VISITS[args.mode](Individual(), visitor) if args.mode in RESEARCH_VISITS else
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
                if not args.cases and args.mode in (VERSATILE,UNIFIED,CONVERSATION_ACCESS,INITIATIVE,NARRATIVE,RECOLLECTION):
                    live_loop(visit,visitor,args.mode,out,args.idle_seconds,args.partner_state)
                    continue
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
