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
from pach_opinions500 import OPINIONS500, OpinionBankVisit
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
from pach_contrast_decline import CONTRAST_DECLINE, ContrastDeclineVisit
from pach_contrast_correction import CONTRAST_CORRECTION, ContrastCorrectionVisit
from pach_first_motive_correction import FIRST_MOTIVE_CORRECTION, FirstMotiveCorrectionVisit
from pach_named_second_motive import NAMED_SECOND_MOTIVE, NamedSecondMotiveVisit
from pach_motive_undecided import MOTIVE_UNDECIDED, MotiveUndecidedVisit
from pach_opinion_acknowledgment import OPINION_ACKNOWLEDGMENT, OpinionAcknowledgmentVisit
from pach_opinion_request import OPINION_REQUEST, OpinionRequestVisit
from pach_opinion_precedence import OPINION_PRECEDENCE, OpinionPrecedenceVisit
from pach_opinion_reason import OPINION_REASON, OpinionReasonVisit
from pach_opinion_challenge import OPINION_CHALLENGE, OpinionChallengeVisit
from pach_challenge_uptake import CHALLENGE_UPTAKE, ChallengeUptakeVisit
from pach_challenge_evidence import CHALLENGE_EVIDENCE, ChallengeEvidenceVisit
from pach_counterexample import COUNTEREXAMPLE, CounterexampleVisit
from pach_claim_structure import CLAIM_STRUCTURE, ClaimStructureVisit
from pach_claim_source import CLAIM_SOURCE, ClaimSourceVisit
from pach_claim_detail import CLAIM_DETAIL, ClaimDetailVisit
from pach_detail_judgment import DETAIL_JUDGMENT, DetailJudgmentVisit
from pach_semantic_judgment import SEMANTIC_JUDGMENT, SemanticJudgmentVisit
from pach_judgment_uptake import JUDGMENT_UPTAKE, JudgmentUptakeVisit
from pach_evidence_detail import EVIDENCE_DETAIL, EvidenceDetailVisit
from pach_inspection_followup import INSPECTION_FOLLOWUP, InspectionFollowupVisit
from pach_conditional_revision import CONDITIONAL_REVISION, ConditionalRevisionVisit
from pach_evidence_intent import EVIDENCE_INTENT, EvidenceIntentVisit
from pach_source_intent import SOURCE_INTENT, SourceIntentVisit
from pach_source_correction import SOURCE_CORRECTION, SourceCorrectionVisit
from pach_report_revision import REPORT_REVISION, ReportRevisionVisit
from pach_competing_reports import COMPETING_REPORTS, CompetingReportsVisit
from pach_source_dependence import SOURCE_DEPENDENCE, SourceDependenceVisit
from pach_observation_dispute import OBSERVATION_DISPUTE, ObservationDisputeVisit
from pach_two_axis_testimony import TWO_AXIS_TESTIMONY, TwoAxisTestimonyVisit
from pach_axis_correction import AXIS_CORRECTION, AxisCorrectionVisit
from pach_testimony_release import TESTIMONY_RELEASE, TestimonyReleaseVisit
from pach_testimony_reentry import TESTIMONY_REENTRY, TestimonyReentryVisit
from pach_reopened_testimony import REOPENED_TESTIMONY, ReopenedTestimonyVisit
from pach_criteria_verification import CRITERIA_VERIFICATION, CriteriaVerificationVisit
from pach_habit_release_custody import HABIT_RELEASE_CUSTODY, HabitReleaseCustodyVisit
from pach_two_suspensions import TWO_SUSPENSIONS, TwoSuspensionsVisit
from pach_return_phrasing import RETURN_PHRASING, ReturnPhrasingVisit
from pach_ordinary_reason import ORDINARY_REASON, OrdinaryReasonVisit
from pach_coercion_challenge import COERCION_CHALLENGE, CoercionChallengeVisit
from pach_objection_transfer import OBJECTION_TRANSFER, ObjectionTransferVisit
from pach_quiet_company import QUIET_COMPANY, QuietCompanyVisit
from pach_privacy_closure import PRIVACY_CLOSURE, PrivacyClosureVisit
from pach_sensory_comparison import SENSORY_COMPARISON, SensoryComparisonVisit
from pach_comparison_conversation import COMPARISON_CONVERSATION, ComparisonConversationVisit
from pach_portrait_judgment import PORTRAIT_JUDGMENT, PortraitJudgmentVisit
from pach_literary_judgment import LITERARY_JUDGMENT, LiteraryJudgmentVisit
from pach_garden_judgment import GARDEN_JUDGMENT, GardenJudgmentVisit
from pach_glass_judgment import GLASS_JUDGMENT, GlassJudgmentVisit
from pach_discovery_judgment import DISCOVERY_JUDGMENT, DiscoveryJudgmentVisit
from pach_clock_position import CLOCK_POSITION, ClockPositionVisit
from pach_invitation_limits import INVITATION_LIMITS, InvitationLimitsVisit
from pach_conversation_intent import CONVERSATION_INTENT, ConversationIntentVisit
from pach_social_valuation import SOCIAL_VALUATION, SocialValuationVisit
from pach_disclosure_continuity import DISCLOSURE_CONTINUITY, DisclosureContinuityVisit
from pach_evidence_threshold import EVIDENCE_THRESHOLD, EvidenceThresholdVisit
from pach_source_status import SOURCE_STATUS, SourceStatusVisit
from pach_reassess_repeat import REASSESS_REPEAT, ReassessRepeatVisit
from pach_reopened_ack import REOPENED_ACK, ReopenedAckVisit
from pach_reopened_reassessment import REOPENED_REASSESSMENT, ReopenedReassessmentVisit
from pach_unresolved_return import UNRESOLVED_RETURN, UnresolvedReturnVisit
from pach_contrast_clarification import CONTRAST_CLARIFICATION, ContrastClarificationVisit
from pach_contextual_motives import CONTEXTUAL_MOTIVES, ContextualMotivesVisit
from pach_answer_uncertainty import ANSWER_UNCERTAINTY, AnswerUncertaintyVisit
from pach_question_comprehension import QUESTION_COMPREHENSION, QuestionComprehensionVisit
from pach_documentary_evidence import DOCUMENTARY_EVIDENCE, DocumentaryEvidenceVisit
from pach_scientific_attribution import SCIENTIFIC_ATTRIBUTION, ScientificAttributionVisit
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=MODES + COMPOSED_MODES + (CONTINUITY_MODE, CHARACTER_MODE, GAMBIT_MODE, LEGACY_MODE, OFFLINE, ORDINARY, HABITS, OBSERVATION, REFERENCE, INDIVIDUAL, FILM_OPINIONS, OPINIONS500, EVIDENCE_RETURN, ERRAND_RECONSIDER, SENSORY_INQUIRY, SENSORY_FOLLOWTHROUGH, ACOUSTIC_CORRECTION, ORDINARY_PROPOSAL, VOCATIVE, KNOCK_REPORT, KNOCK_NEGATIVE, MOVEMENT_ELLIPSIS, POSITION_LOSS, POSITION_RETURN, REFLECTION_OBJECTION, REFLECTION_RETRIAL, REFLECTION_RETRIAL_RESULT, LABEL_EVIDENCE, QUESTION_RETURN, MISSED_ANSWER, MOTIVATION, ANSWER_FOLLOWTHROUGH, RECIPROCAL_INTEREST, RECIPROCAL_CLOSURE, RECIPROCAL_OBJECTION, OBJECTION_ACKNOWLEDGMENT, TOPIC_REENTRY, MATERIAL_LIMITATION, MOTIVE_RECIPROCAL, TRADE_MOTIVES, TRADE_RECIPROCAL, TRADE_FOLLOWTHROUGH, TRADE_INQUIRY, TRADE_INQUIRY_BRANCHES, ART_PRINT_INQUIRY, INQUIRY_PARAPHRASE, CONDITIONAL_INQUIRY, TERMINAL_CLARIFICATION, PREFERENCE_PIVOT, MUSIC_RESPONSE, MUSIC_REASON, PREFERENCE_GENERAL, PREFERENCE_PHRASING, OVERDUE_LOAN, FLATTERING_LETTER, CONCERT, SUPPER, KINDNESS, SOCIAL_OBLIGATION, OBLIGATION_REVISION, OBLIGATION_WITHDRAWAL, NOTICE_PHRASING, NOTICE_CORRECTION, NOTICE_CORRECTION_TRANSFER, NOTICE_CHANNEL, NOTICE_MESSENGER, NOTICE_SERVANT, SCIENTIFIC_ATTRIBUTION, DOCUMENTARY_EVIDENCE, QUESTION_PURPOSE, QUESTION_COMPREHENSION, ANSWER_UNCERTAINTY, MIXED_MOTIVES, CONTEXTUAL_MOTIVES, CONTRAST_CLARIFICATION, CONTRAST_DECLINE, CONTRAST_CORRECTION, FIRST_MOTIVE_CORRECTION, NAMED_SECOND_MOTIVE, MOTIVE_UNDECIDED, OPINION_ACKNOWLEDGMENT, OPINION_REQUEST, OPINION_PRECEDENCE, OPINION_REASON, OPINION_CHALLENGE, CHALLENGE_UPTAKE, CHALLENGE_EVIDENCE, COUNTEREXAMPLE, CLAIM_STRUCTURE, CLAIM_SOURCE, CLAIM_DETAIL, DETAIL_JUDGMENT, SEMANTIC_JUDGMENT, JUDGMENT_UPTAKE, EVIDENCE_DETAIL, INSPECTION_FOLLOWUP, CONDITIONAL_REVISION, UNRESOLVED_RETURN, REOPENED_REASSESSMENT, REOPENED_ACK, REASSESS_REPEAT, SOURCE_STATUS, EVIDENCE_THRESHOLD, EVIDENCE_INTENT, SOURCE_INTENT, SOURCE_CORRECTION, REPORT_REVISION, COMPETING_REPORTS, SOURCE_DEPENDENCE, OBSERVATION_DISPUTE, TWO_AXIS_TESTIMONY, AXIS_CORRECTION, TESTIMONY_RELEASE, TESTIMONY_REENTRY, REOPENED_TESTIMONY, CRITERIA_VERIFICATION, HABIT_RELEASE_CUSTODY, TWO_SUSPENSIONS, RETURN_PHRASING, ORDINARY_REASON, COERCION_CHALLENGE, OBJECTION_TRANSFER, QUIET_COMPANY, PRIVACY_CLOSURE, SENSORY_COMPARISON, COMPARISON_CONVERSATION, PORTRAIT_JUDGMENT, LITERARY_JUDGMENT, GARDEN_JUDGMENT, GLASS_JUDGMENT, DISCOVERY_JUDGMENT, CLOCK_POSITION, INVITATION_LIMITS, CONVERSATION_INTENT, SOCIAL_VALUATION, DISCLOSURE_CONTINUITY), required=True)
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
            visit = (DisclosureContinuityVisit(Individual(), visitor) if args.mode == DISCLOSURE_CONTINUITY else
                     SocialValuationVisit(Individual(), visitor) if args.mode == SOCIAL_VALUATION else
                     ConversationIntentVisit(Individual(), visitor) if args.mode == CONVERSATION_INTENT else
                     InvitationLimitsVisit(Individual(), visitor) if args.mode == INVITATION_LIMITS else
                     ClockPositionVisit(Individual(), visitor) if args.mode == CLOCK_POSITION else
                     DiscoveryJudgmentVisit(Individual(), visitor) if args.mode == DISCOVERY_JUDGMENT else
                     GlassJudgmentVisit(Individual(), visitor) if args.mode == GLASS_JUDGMENT else
                     GardenJudgmentVisit(Individual(), visitor) if args.mode == GARDEN_JUDGMENT else
                     LiteraryJudgmentVisit(Individual(), visitor) if args.mode == LITERARY_JUDGMENT else
                     PortraitJudgmentVisit(Individual(), visitor) if args.mode == PORTRAIT_JUDGMENT else
                     ComparisonConversationVisit(Individual(), visitor) if args.mode == COMPARISON_CONVERSATION else
                     SensoryComparisonVisit(Individual(), visitor) if args.mode == SENSORY_COMPARISON else
                     PrivacyClosureVisit(Individual(), visitor) if args.mode == PRIVACY_CLOSURE else
                     QuietCompanyVisit(Individual(), visitor) if args.mode == QUIET_COMPANY else
                     ObjectionTransferVisit(Individual(), visitor) if args.mode == OBJECTION_TRANSFER else
                     CoercionChallengeVisit(Individual(), visitor) if args.mode == COERCION_CHALLENGE else
                     OrdinaryReasonVisit(Individual(), visitor) if args.mode == ORDINARY_REASON else
                     ReturnPhrasingVisit(Individual(), visitor) if args.mode == RETURN_PHRASING else
                     TwoSuspensionsVisit(Individual(), visitor) if args.mode == TWO_SUSPENSIONS else
                     HabitReleaseCustodyVisit(Individual(), visitor) if args.mode == HABIT_RELEASE_CUSTODY else
                     CriteriaVerificationVisit(Individual(), visitor) if args.mode == CRITERIA_VERIFICATION else
                     ReopenedTestimonyVisit(Individual(), visitor) if args.mode == REOPENED_TESTIMONY else
                     TestimonyReentryVisit(Individual(), visitor) if args.mode == TESTIMONY_REENTRY else
                     TestimonyReleaseVisit(Individual(), visitor) if args.mode == TESTIMONY_RELEASE else
                     AxisCorrectionVisit(Individual(), visitor) if args.mode == AXIS_CORRECTION else
                     TwoAxisTestimonyVisit(Individual(), visitor) if args.mode == TWO_AXIS_TESTIMONY else
                     ObservationDisputeVisit(Individual(), visitor) if args.mode == OBSERVATION_DISPUTE else
                     SourceDependenceVisit(Individual(), visitor) if args.mode == SOURCE_DEPENDENCE else
                     CompetingReportsVisit(Individual(), visitor) if args.mode == COMPETING_REPORTS else
                     ReportRevisionVisit(Individual(), visitor) if args.mode == REPORT_REVISION else
                     SourceCorrectionVisit(Individual(), visitor) if args.mode == SOURCE_CORRECTION else
                     SourceIntentVisit(Individual(), visitor) if args.mode == SOURCE_INTENT else
                     EvidenceIntentVisit(Individual(), visitor) if args.mode == EVIDENCE_INTENT else
                     EvidenceThresholdVisit(Individual(), visitor) if args.mode == EVIDENCE_THRESHOLD else
                     SourceStatusVisit(Individual(), visitor) if args.mode == SOURCE_STATUS else
                     ReassessRepeatVisit(Individual(), visitor) if args.mode == REASSESS_REPEAT else
                     ReopenedAckVisit(Individual(), visitor) if args.mode == REOPENED_ACK else
                     ReopenedReassessmentVisit(Individual(), visitor) if args.mode == REOPENED_REASSESSMENT else
                     UnresolvedReturnVisit(Individual(), visitor) if args.mode == UNRESOLVED_RETURN else
                     ConditionalRevisionVisit(Individual(), visitor) if args.mode == CONDITIONAL_REVISION else
                     InspectionFollowupVisit(Individual(), visitor) if args.mode == INSPECTION_FOLLOWUP else
                     EvidenceDetailVisit(Individual(), visitor) if args.mode == EVIDENCE_DETAIL else
                     JudgmentUptakeVisit(Individual(), visitor) if args.mode == JUDGMENT_UPTAKE else
                     SemanticJudgmentVisit(Individual(), visitor) if args.mode == SEMANTIC_JUDGMENT else
                     DetailJudgmentVisit(Individual(), visitor) if args.mode == DETAIL_JUDGMENT else
                     ClaimDetailVisit(Individual(), visitor) if args.mode == CLAIM_DETAIL else
                     ClaimSourceVisit(Individual(), visitor) if args.mode == CLAIM_SOURCE else
                     ClaimStructureVisit(Individual(), visitor) if args.mode == CLAIM_STRUCTURE else
                     CounterexampleVisit(Individual(), visitor) if args.mode == COUNTEREXAMPLE else
                     ChallengeEvidenceVisit(Individual(), visitor) if args.mode == CHALLENGE_EVIDENCE else
                     ChallengeUptakeVisit(Individual(), visitor) if args.mode == CHALLENGE_UPTAKE else
                     OpinionChallengeVisit(Individual(), visitor) if args.mode == OPINION_CHALLENGE else
                     OpinionReasonVisit(Individual(), visitor) if args.mode == OPINION_REASON else
                     OpinionPrecedenceVisit(Individual(), visitor) if args.mode == OPINION_PRECEDENCE else
                     OpinionRequestVisit(Individual(), visitor) if args.mode == OPINION_REQUEST else
                     OpinionAcknowledgmentVisit(Individual(), visitor) if args.mode == OPINION_ACKNOWLEDGMENT else
                     MotiveUndecidedVisit(Individual(), visitor) if args.mode == MOTIVE_UNDECIDED else
                     NamedSecondMotiveVisit(Individual(), visitor) if args.mode == NAMED_SECOND_MOTIVE else
                     FirstMotiveCorrectionVisit(Individual(), visitor) if args.mode == FIRST_MOTIVE_CORRECTION else
                     ContrastCorrectionVisit(Individual(), visitor) if args.mode == CONTRAST_CORRECTION else
                     ContrastDeclineVisit(Individual(), visitor) if args.mode == CONTRAST_DECLINE else
                     ContrastClarificationVisit(Individual(), visitor) if args.mode == CONTRAST_CLARIFICATION else
                     ContextualMotivesVisit(Individual(), visitor) if args.mode == CONTEXTUAL_MOTIVES else
                     MixedMotivesVisit(Individual(), visitor) if args.mode == MIXED_MOTIVES else
                     AnswerUncertaintyVisit(Individual(), visitor) if args.mode == ANSWER_UNCERTAINTY else
                     QuestionComprehensionVisit(Individual(), visitor) if args.mode == QUESTION_COMPREHENSION else
                     QuestionPurposeVisit(Individual(), visitor) if args.mode == QUESTION_PURPOSE else
                     DocumentaryEvidenceVisit(Individual(), visitor) if args.mode == DOCUMENTARY_EVIDENCE else
                     ScientificAttributionVisit(Individual(), visitor) if args.mode == SCIENTIFIC_ATTRIBUTION else
                     NoticeServantVisit(Individual(), visitor) if args.mode == NOTICE_SERVANT else
                     NoticeMessengerVisit(Individual(), visitor) if args.mode == NOTICE_MESSENGER else
                     NoticeChannelVisit(Individual(), visitor) if args.mode == NOTICE_CHANNEL else
                     NoticeCorrectionTransferVisit(Individual(), visitor) if args.mode == NOTICE_CORRECTION_TRANSFER else
                     NoticeCorrectionVisit(Individual(), visitor) if args.mode == NOTICE_CORRECTION else
                     NoticePhrasingVisit(Individual(), visitor) if args.mode == NOTICE_PHRASING else
                     ObligationWithdrawalVisit(Individual(), visitor) if args.mode == OBLIGATION_WITHDRAWAL else
                     ObligationRevisionVisit(Individual(), visitor) if args.mode == OBLIGATION_REVISION else
                     SocialObligationVisit(Individual(), visitor) if args.mode == SOCIAL_OBLIGATION else
                     KindnessVisit(Individual(), visitor) if args.mode == KINDNESS else
                     SupperVisit(Individual(), visitor) if args.mode == SUPPER else
                     ConcertVisit(Individual(), visitor) if args.mode == CONCERT else
                     FlatteringLetterVisit(Individual(), visitor) if args.mode == FLATTERING_LETTER else
                     OverdueLoanVisit(Individual(), visitor) if args.mode == OVERDUE_LOAN else
                     PreferencePhrasingVisit(Individual(), visitor) if args.mode == PREFERENCE_PHRASING else
                     PreferenceGeneralVisit(Individual(), visitor) if args.mode == PREFERENCE_GENERAL else
                     MusicReasonVisit(Individual(), visitor) if args.mode == MUSIC_REASON else
                     MusicResponseVisit(Individual(), visitor) if args.mode == MUSIC_RESPONSE else
                     PreferencePivotVisit(Individual(), visitor) if args.mode == PREFERENCE_PIVOT else
                     TerminalClarificationVisit(Individual(), visitor) if args.mode == TERMINAL_CLARIFICATION else
                     ConditionalInquiryVisit(Individual(), visitor) if args.mode == CONDITIONAL_INQUIRY else
                     InquiryParaphraseVisit(Individual(), visitor) if args.mode == INQUIRY_PARAPHRASE else
                     ArtPrintInquiryVisit(Individual(), visitor) if args.mode == ART_PRINT_INQUIRY else
                     TradeInquiryBranchesVisit(Individual(), visitor) if args.mode == TRADE_INQUIRY_BRANCHES else
                     TradeInquiryVisit(Individual(), visitor) if args.mode == TRADE_INQUIRY else
                     TradeFollowthroughVisit(Individual(), visitor) if args.mode == TRADE_FOLLOWTHROUGH else
                     TradeReciprocalVisit(Individual(), visitor) if args.mode == TRADE_RECIPROCAL else
                     TradeMotiveVisit(Individual(), visitor) if args.mode == TRADE_MOTIVES else
                     MotiveReciprocalVisit(Individual(), visitor) if args.mode == MOTIVE_RECIPROCAL else
                     MaterialLimitationVisit(Individual(), visitor) if args.mode == MATERIAL_LIMITATION else
                     TopicReentryVisit(Individual(), visitor) if args.mode == TOPIC_REENTRY else
                     ObjectionAcknowledgmentVisit(Individual(), visitor) if args.mode == OBJECTION_ACKNOWLEDGMENT else
                     ReciprocalObjectionVisit(Individual(), visitor) if args.mode == RECIPROCAL_OBJECTION else
                     ReciprocalClosureVisit(Individual(), visitor) if args.mode == RECIPROCAL_CLOSURE else
                     ReciprocalInterestVisit(Individual(), visitor) if args.mode == RECIPROCAL_INTEREST else
                     AnswerFollowthroughVisit(Individual(), visitor) if args.mode == ANSWER_FOLLOWTHROUGH else
                     MotivationVisit(Individual(), visitor) if args.mode == MOTIVATION else
                     MissedAnswerVisit(Individual(), visitor) if args.mode == MISSED_ANSWER else
                     QuestionReturnVisit(Individual(), visitor) if args.mode == QUESTION_RETURN else
                     LabelEvidenceVisit(Individual(), visitor) if args.mode == LABEL_EVIDENCE else
                     ReflectionRetrialResultVisit(Individual(), visitor) if args.mode == REFLECTION_RETRIAL_RESULT else
                     ReflectionRetrialVisit(Individual(), visitor) if args.mode == REFLECTION_RETRIAL else
                     ReflectionObjectionVisit(Individual(), visitor) if args.mode == REFLECTION_OBJECTION else
                     PositionReturnVisit(Individual(), visitor) if args.mode == POSITION_RETURN else
                     PositionLossVisit(Individual(), visitor) if args.mode == POSITION_LOSS else
                     MovementEllipsisVisit(Individual(), visitor) if args.mode == MOVEMENT_ELLIPSIS else
                     KnockNegativeVisit(Individual(), visitor) if args.mode == KNOCK_NEGATIVE else
                     KnockReportVisit(Individual(), visitor) if args.mode == KNOCK_REPORT else
                     VocativeVisit(Individual(), visitor) if args.mode == VOCATIVE else
                     OrdinaryProposalVisit(Individual(), visitor) if args.mode == ORDINARY_PROPOSAL else
                     AcousticCorrectionVisit(Individual(), visitor) if args.mode == ACOUSTIC_CORRECTION else
                     SensoryFollowthroughVisit(Individual(), visitor) if args.mode == SENSORY_FOLLOWTHROUGH else
                     SensoryInquiryVisit(Individual(), visitor) if args.mode == SENSORY_INQUIRY else
                     ErrandReconsiderVisit(Individual(), visitor) if args.mode == ERRAND_RECONSIDER else
                     EvidenceReturnVisit(Individual(), visitor) if args.mode == EVIDENCE_RETURN else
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
