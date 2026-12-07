"""One candidate using existing offline authored conversational rules.

No generator, new authoring language, or cognitive subsystem.
The separate original classes remain available as controls.
"""
from pach_errand_reconsider import ErrandReconsiderMixin
from pach_evidence_return import EvidenceReturnMixin
from pach_private_life import PrivateLifeVisit
from pach_opinions500 import VersatileOpinionVisit

UNIFIED = "hybrid-integrated-unified-dialogue-offline"

from pach_public_initiative import PublicInitiativeMixin

class UnifiedConversationVisit(PublicInitiativeMixin, ErrandReconsiderMixin, EvidenceReturnMixin,
                               PrivateLifeVisit, VersatileOpinionVisit):
    """Combine existing cooperative rule layers in one visit."""


from pach_conversation_access import ConversationAccessMixin

CONVERSATION_ACCESS = "hybrid-integrated-conversation-access-offline"

class ConversationAccessVisit(ConversationAccessMixin, UnifiedConversationVisit):
    """Newcomer conversational access candidate; unified remains the control."""


from pach_access_initiative import InitiativeMixin

INITIATIVE = "hybrid-integrated-conversation-initiative-offline"

class InitiativeVisit(InitiativeMixin, ConversationAccessVisit):
    """Optional more active conversational candidate; access remains a control."""


from pach_visitor_narrative import NarrativeMixin

NARRATIVE = "hybrid-integrated-conversation-narrative-offline"

class NarrativeVisit(NarrativeMixin, InitiativeVisit):
    """Visitor narrative candidate; all earlier conversation modes remain available."""


from pach_recollection import RecollectionMixin

RECOLLECTION = "hybrid-integrated-conversation-recollection-offline"

class RecollectionVisit(RecollectionMixin, NarrativeVisit):
    """Existing public biography recalled during visitor-led conversation."""
