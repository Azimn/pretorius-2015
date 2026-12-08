"""One candidate using existing offline authored conversational rules.

No generator, new authoring language, or cognitive subsystem.
The separate original classes remain available as controls.
"""
from pach_errand_reconsider import ErrandReconsiderMixin, _REQUEST
from pach_habits import clauses
from pach_observation import clean, _QUOTED
from pach_evidence_return import EvidenceReturnMixin
from pach_private_life import PrivateLifeVisit
from pach_opinions500 import VersatileOpinionVisit
from pach_identity_boundary import inspect as inspect_identity

UNIFIED = "hybrid-integrated-unified-dialogue-offline"

from pach_public_initiative import PublicInitiativeMixin

class UnifiedConversationVisit(PublicInitiativeMixin, ErrandReconsiderMixin, EvidenceReturnMixin,
                               PrivateLifeVisit, VersatileOpinionVisit):
    """Combine existing cooperative rule layers in one visit."""

    @property
    def trust(self):
        return self.discretion.value

    @trust.setter
    def trust(self, value):
        self.discretion.value=max(0,min(6,int(value)))

    def _earn(self,key):
        # Share the relationship score and per-encounter budget with the
        # critical-readings route. Historical PrivateLifeVisit stays intact.
        turn=len(self.history)
        ident="private:"+key
        if (key not in self._credit and len(self.discretion.earned)<2
                and turn-self._last_credit_turn>=2):
            self._credit.add(key)
            self.discretion.earned.add(ident)
            self.trust=min(6,self.trust+1)
            self._last_credit_turn=turn

    def turn(self,text):
        raw=text.strip()
        if raw and len(raw)<=1200 and inspect_identity(raw):
            # Guard before archive or graph recognition, not after. Never
            # allow a parallel authored route to supersede refusal.
            self.private_focus=None
            self.private_depth=0
            self._social_focus=None
            self.archive_recall.clear()
            self.initiative.clear()
            self.graphs.clear(True)
            self._initiative_focus=None
            self._refused_room_item=None
            reply,trace=VersatileOpinionVisit.turn(self,raw)
            # A narrow, ordinary room favor may be reconsidered when the
            # visitor later provides a genuine reason; no action is executed.
            parts=clauses(raw)
            if (len(parts)==1 and not _QUOTED.search(raw)
                    and trace.get("boundary_family")=="errand"
                    and trace.get("retrieved")==["boundary:polite_service"]):
                match=_REQUEST.fullmatch(clean(parts[0]))
                if match:
                    self._refused_room_item=match["object"].lower()
            return reply,trace
        before=self.trust
        reply,trace=super().turn(text)
        if self.trust>before+1:
            self.trust=before+1
            trace["trust"]=self.trust
        return reply,trace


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
from pach_grounding import resolve as ground_public, verified_card, safe, Hit, Focus
from pach_narration import interpret as interpret_narration
from pach_donor_access import propose as donor_propose
from pach_response_selection import choose_public
from pach_public_thread import observe as observe_thread, propose as propose_thread

RECOLLECTION = "hybrid-integrated-conversation-recollection-offline"

class RecollectionVisit(RecollectionMixin, NarrativeVisit):
    """Existing public biography plus bounded public grounding after all established routes."""

    public_competition = False
    public_thread_continuity = True

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.grounding_focus = None
        self.grounding_card = None
        self.public_thread = None

    def turn(self, text):
        if not self.public_thread_continuity:
            return self._turn_native(text)
        raw=text.strip()
        previous=self.history[-1][1] if self.history else ""
        old,self.public_thread=self.public_thread,None
        reply,trace=self._turn_native(text)
        if trace.get("calls")!=0 or not self.history or self.history[-1]!=(raw,reply):
            return reply,trace
        blocked=getattr(self,"_blocked",set())
        self.public_thread=observe_thread(raw,reply,trace,old,blocked)
        if trace.get("route")!="repair":
            return reply,trace
        recent={s for _,s in self.history[-8:-1]}
        move=propose_thread(raw,previous,old,recent,blocked)
        if not move:
            return reply,trace
        self.history[-1]=(raw,move.speech)
        self.public_thread=move.thread
        self.access_repairs=0
        self.access_focus=None
        self.grounding_focus=self.grounding_card=None
        self.initiative.clear()
        self._initiative_focus=None
        self._quiet_available=False
        self._used_followups.clear()
        self.reference_focus=self.observations=self.dispute=self._last_gambit=None
        self.film_active=self.habit=self.ordinary_topic=None
        if move.thread.kind=="opinion":
            self.private_focus=None
            self.private_depth=0
            self.bank_topic=move.key
            self.bank_used=set(move.thread.used)
            self.grounding_card=move.key
        else:
            self.bank_topic=None
            self.bank_used.clear()
            self.private_focus=move.key
            self.private_depth=len(move.thread.used)-1
        trace.update(route="public_thread",superseded_route="repair",
                     reason="actual spoken public thread continuation",
                     retrieved=["thread:"+move.key+":"+move.act],
                     thread_kind=move.thread.kind,thread_key=move.key,thread_act=move.act,
                     covered=[0],unhandled=[])
        return move.speech,trace

    def _turn_native(self, text):
        raw = text.strip()
        previous = self.history[-1][1] if self.history else ""
        focus, self.grounding_focus = self.grounding_focus, None
        card, self.grounding_card = self.grounding_card, None
        reply, trace = super().turn(text)
        self.grounding_card = verified_card(reply, trace)
        if trace.get("route") != "repair" or trace.get("calls") != 0:
            return reply, trace
        if not self.history or self.history[-1] != (raw, reply):
            return reply, trace
        recent = {s for _, s in self.history[-7:-1]}
        move = None
        if self.public_competition:
            hits, move, audit = choose_public(raw, previous, focus, card, recent)
            trace['public_candidates'] = audit
        else:
            hits = ground_public(raw, previous, focus, card)
            if not hits and safe(raw):
                narrated = interpret_narration(raw, previous, focus)
                if narrated:
                    hits = (Hit("narration:" + narrated.relation, narrated.speech,
                                Focus("narration:" + narrated.relation, narrated.subject, narrated.speech, narrated.stage)),)
            if not hits:
                move = donor_propose(raw, recent)
        if not hits:
            if not move:
                return reply, trace
            self.history[-1] = (raw, move.speech)
            self.access_repairs = 0
            self.access_focus = None
            trace.update(route="donor_pragmatic", superseded_route="repair",
                         reason="reviewed public communicative act", retrieved=["donor:" + move.key],
                         covered=list(move.covered), unhandled=list(move.unhandled),
                         reaction_partial=move.partial)
            return move.speech, trace
        spoken = " ".join(h.speech for h in hits)
        if spoken in {s for _, s in self.history[-7:-1]} and not any(h.act == "question" for h in hits):
            return reply, trace
        self.history[-1] = (raw, spoken)
        self.grounding_focus = hits[-1].focus
        self.grounding_card = hits[-1].card if len(hits) == 1 and hits[-1].act == "question" else None
        self.access_repairs = 0
        self.access_focus = None
        if self.grounding_card:
            self.bank_topic = self.grounding_card
            self.bank_used.clear()
        trace.update(route="grounded_public", superseded_route="repair",
                     reason="compositional public language grounding",
                     retrieved=[("grounding:" + h.key + ":" + h.card) if h.card else ("grounding:" + h.key) for h in hits],
                     covered=list(range(len(clauses(raw)))), unhandled=[],
                     grounding_acts=[h.act for h in hits],
                     grounding_subject=self.grounding_focus.subject if self.grounding_focus else None,
                     grounding_provenance="visitor report" if self.grounding_focus else "authored public opinion")
        return spoken, trace
