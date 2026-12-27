"""One candidate using existing offline authored conversational rules.

No generator, new authoring language, or cognitive subsystem.
The separate original classes remain available as controls.
"""
from pach_errand_reconsider import ErrandReconsiderMixin, _REQUEST
from pach_habits import clauses
import pach_scientific_attribution as testimony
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
from pach_quality import propose as quality_propose, existing_key as quality_existing, reciprocal as quality_reciprocal
from pach_response_selection import choose_public
from pach_public_thread import (observe as observe_thread, propose as propose_thread, propose_scene,
                                eligible as thread_eligible, released as thread_released,
                                repeat_terminal_evidence)
from pach_conversation_graphs import GRAPHS
from pach_sensory_inquiry import SensoryInquiryMixin
from pach_semantic_topics import recognize as recognize_topic, discussion as semantic_discussion
from pach_private_life import STORIES
from pach_front_door import authorize as authorize_front, proposal as front_proposal
from pach_commons import surface
from time import perf_counter
import re

RECOLLECTION = "hybrid-integrated-conversation-recollection-offline"

class RecollectionVisit(SensoryInquiryMixin, RecollectionMixin, NarrativeVisit):
    """Existing public biography plus bounded public grounding after all established routes."""

    acknowledge_report_corrections = True
    public_competition = False
    public_thread_continuity = True
    general_public_rejoinders = True
    verified_front_door = True

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.grounding_focus = None
        self.grounding_card = None
        self.public_thread = None
        self.quality_focus = None
        self.no_questions = False
        self._testimony = self._motive = self._qualified = None

    def turn(self, text):
        raw = text.strip()
        previous = self.history[-1] if self.history else None
        bound = self._testimony
        reply, trace = self._ordinary_turn(text)
        qualified, self._qualified = self._qualified, None
        pending, self._motive = self._motive, None
        self._testimony = None
        if (self.no_questions or trace.get("calls") != 0 or _QUOTED.search(raw)
                or not self.history or self.history[-1] != (raw, reply)):
            return reply, trace
        if (qualified and qualified[:2] == (self.visitor, previous)
                and trace.get("route") == "repair"):
            from pach_delivered_motives import recall
            result = recall(qualified[2], raw)
            if result:
                context, line = result
                self.history[-1] = (raw, line)
                remaining = tuple(pair for pair in qualified[2] if pair[0] != context)
                if remaining:
                    self._qualified = (self.visitor, self.history[-1], remaining)
                trace.update(route="qualified_recall", superseded_route="repair",
                             reason="adjacent visitor statement", covered=[0], unhandled=[],
                             retrieved=["contextual_motives"], durable_preference=False,
                             verified_fact=False)
                return line, trace
        if trace.get("route") == "habit":
            from pach_delivered_motives import bind
            slot = bind(raw, reply, trace)
            if slot:
                self._motive = (self.visitor, self.history[-1], slot)
        elif (pending and pending[:2] == (self.visitor, previous)
              and trace.get("route") == "repair"):
            from pach_delivered_motives import answer
            outcome = answer(pending[2], raw)
            if outcome:
                route, line, answers = outcome
                self.history[-1] = (raw, line)
                if route == "contextual_motives":
                    pairs = tuple((a["context"], a["answer_kind"]) for a in answers)
                    self._qualified = (self.visitor, self.history[-1], pairs)
                trace.update(route=route, superseded_route="repair", covered=[0], unhandled=[],
                             reason="answer to delivered question", subject=pending[2].kind,
                             retrieved=[route + ":" + a["answer_kind"] for a in answers],
                             qualified_answers=answers, durable_preference=False,
                             verified_fact=False, commitment_created=False)
                return line, trace
        if trace.get("route") == "observation":
            thread = self.observations
            if (thread and len(thread.reports) == 1 and thread.trials is None
                    and testimony.direct_report(raw)):
                self._testimony = (self.visitor, self.history[-1], thread.reports[0])
            return reply, trace
        if not bound or bound[:2] != (self.visitor, previous):
            return reply, trace
        if trace.get("route") not in ("repair", "grounded_public"):
            return reply, trace
        prior = bound[2]
        import pach_documentary_evidence as documents
        if isinstance(prior, testimony.ScientificEvidence):
            result = testimony.follow(prior, raw)
        elif isinstance(prior, documents.DocumentaryEvidence):
            result = documents.follow(prior, raw)
        else:
            result = testimony.begin(prior, raw) or documents.begin(prior, raw)
        if not result:
            return reply, trace
        state, stage, line = result
        self.history[-1] = (raw, line)
        self._testimony = (self.visitor, self.history[-1], state)
        if isinstance(state, documents.DocumentaryEvidence):
            trace.update(superseded_route=trace["route"], route="documentary_evidence",
                         reason="reported document", retrieved=["documentary_evidence:" + stage],
                         covered=[0], unhandled=[], reported_basis=state.basis,
                         document=state.document, document_inspected=False, verified_fact=False)
            return line, trace
        trace.update(superseded_route=trace["route"], route="scientific_attribution",
                     reason="attributed scientific report", retrieved=["scientific_attribution:" + stage],
                     covered=[0], unhandled=[], reported_basis=state.basis,
                     third_party_source=state.source, verified_fact=False)
        return line, trace

    def _ordinary_turn(self, text):
        raw = text.strip()
        body = surface(raw)
        if self.verified_front_door and re.fullmatch(
                r"(?:please )?(?:no more questions|do not ask me any more questions|don't ask me any more questions|stop asking me questions)(?: (?:tonight|this evening|for now))?(?:,? please)?", body):
            self.no_questions = True
            self.graphs.clear(True)
            self.public_thread = self.grounding_focus = self.grounding_card = None
            self.access_focus = self.quality_focus = self.private_focus = None
            self.bank_topic = self._initiative_focus = self._social_focus = None
            self.initiative.clear()
            self._quiet_available = False
            self.archive_recall.clear()
            reply, trace = self._emit(raw, "Certainly. We needn't fill every silence.", None,
                                      "visitor requested no questions", perf_counter())
            trace.update(route="visitor_boundary", retrieved=["boundary:no_questions"], covered=[0], unhandled=[])
            return reply, trace
        if self.no_questions and re.fullmatch(r"(?:you can|you may|feel free to) ask (?:me )?questions again", body):
            self.no_questions = False
            reply, trace = self._emit(raw, "Very well.", None, "visitor lifted question boundary", perf_counter())
            trace.update(route="visitor_boundary",retrieved=["boundary:questions_allowed"],covered=[0],unhandled=[])
            return reply, trace
        reply, trace = super().turn(text)
        if self.no_questions and "?" in reply and self.history and self.history[-1] == (raw,reply):
            # Keep a complete public answer when only the final invitation asks a question.
            lead, separator, invitation = reply.rpartition(". ")
            keep = (trace.get("route") == "conversation_access" and separator and lead
                    and "?" not in lead and invitation.endswith("?")
                    and invitation.count("?") == 1 and not trace.get("unhandled")
                    and not trace.get("reaction_partial"))
            if keep:
                reply = lead + "."
            else:
                reply = ("I am afraid I have not quite understood you." if trace.get("route") == "repair"
                         else "Very well. I shall not press you.")
            self.history[-1] = (raw, reply)
            self.graphs.clear(True)
            self.public_thread = self.grounding_focus = self.grounding_card = None
            self.access_focus = self.quality_focus = self.private_focus = None
            self.bank_topic = self._initiative_focus = self._social_focus = None
            self.initiative.clear()
            self.archive_recall.clear()
            trace.update(question_suppressed=True)
            if not keep:
                trace.update(covered=[], unhandled=list(range(len(clauses(raw)))))
        return reply, trace

    def _general_rejoinder_eligible(self, raw):
        return (self.public_thread_continuity and self.general_public_rejoinders
                and thread_eligible(raw) and not thread_released(raw))

    def _last_turn_scene(self, raw):
        # The graph handles lifecycle and exact authored edges first.
        if not self.public_thread_continuity or not self.history:
            return None
        return propose_scene(raw, self.history[-1][1], self.public_thread,
                             self.graphs.active, self._blocked, self.graphs.closed)

    def _sensory_parent_turn(self, text):
        if not self.public_thread_continuity:
            return self._turn_native(text)
        raw=text.strip()
        prior=self.history[-1] if self.history else None
        previous=prior[1] if prior else ""
        old=self.public_thread
        old_graph, old_spoken = self.graphs.active, self.graphs.last_spoken
        reply,trace=self._turn_native(text)
        self.public_thread=None
        if trace.get("calls")!=0 or not self.history or self.history[-1]!=(raw,reply):
            return reply,trace
        blocked=getattr(self,"_blocked",set())
        self.public_thread=observe_thread(raw,reply,trace,old,blocked)
        focus = self.public_thread
        if focus and focus.kind == "scene":
            trace.update(thread_kind="scene", thread_key=focus.key, thread_subject=GRAPHS[focus.key]["label"],
                         thread_referent=focus.referent, thread_invited=focus.invited)
        if trace.get("route")!="repair":
            return reply,trace
        # Completion is not an active thread. Only an immediately repeated
        # question about the exact terminal public evidence can get a single
        # restatement. Native routes and visitor boundaries retain precedence.
        terminal = None
        if not self.no_questions and self.graphs.active is None:
            terminal = repeat_terminal_evidence(raw, prior, old_spoken, len(self.history)-1,
                                                old_graph, self.graphs.closed,
                                                self.graphs.withheld, blocked)
        if terminal:
            self.history[-1] = (raw, terminal)
            self.graphs.last_spoken = None
            self.access_repairs = 0
            self.access_focus = self.grounding_focus = self.grounding_card = None
            trace.update(route="public_thread", superseded_route="repair",
                         thread_key="garden_correction", thread_act="terminal_restatement",
                         retrieved=["graph:garden_correction:thread_observed_evidence"],
                         reason="restated actual terminal evidence without reopening",
                         covered=[0], unhandled=[])
            return terminal,trace
        recent={s for _,s in self.history[-8:-1]}
        # Resolve the explicitly invited referent, without inferring the
        # answer to an independent second clause or inventing a premise.
        if (self.verified_front_door and old_graph and old_graph[0] == "photo_frame"
                and old_spoken and old_spoken[1] == len(self.history)-1
                and old_spoken[2] == "rejoin_clarify"
                and previous == old_spoken[4] == "Do you mean what the camera records, or what the frame leaves out?"
                and GRAPHS["photo_frame"]["topic"] not in blocked and safe(raw)):
            parts = clauses(raw)
            if len(parts) > 1 and re.fullmatch(
                    r"(?:i mean |i meant )?(?:the part |what is )?(?:outside the frame|left outside the frame|what the frame leaves out)",
                    surface(parts[0])):
                line = "What is absent may be important to the occasion."
                self.history[-1] = (raw,line)
                self.graphs.active = old_graph
                self.graphs.suspended = [b for b in self.graphs.suspended if b.graph != old_graph[0]]
                self.graphs.last_spoken = ("photo_frame",len(self.history),"photo_referent",old_graph[1],line)
                self.access_repairs=0
                trace.update(route="conversation_graph",superseded_route="repair",
                             graph_act="photo_referent",graph_node=old_graph[1],
                             retrieved=["graph:photo_frame:photo_referent"],
                             covered=[0],unhandled=list(range(1,len(parts))),reaction_partial=True)
                return line,trace
        move=propose_thread(raw,previous,old,recent,blocked)
        generalized=False
        if not move and self.general_public_rejoinders:
            move=propose_thread(raw,previous,old,recent,blocked,general_acts=True,withheld=self.graphs.withheld)
            generalized=bool(move)
        front = None
        if not move and self.verified_front_door and thread_eligible(raw):
            front, shortlist = authorize_front(raw, blocked, self.graphs.withheld, recent)
            trace["front_shortlist"] = list(shortlist)
            if front:
                move = front_proposal(front)
                if front.kind in {"graph", "film"}:
                    self.history[-1] = (raw, front.speech)
                    self.access_repairs = 0
                    self.access_focus = None
                    if front.kind == "graph":
                        self.graphs.active = (front.key, "root")
                        self.graphs.suspended = [b for b in self.graphs.suspended if b.graph != front.key]
                        self.graphs.ever = True
                        self.graphs.last_spoken = (front.key, len(self.history), "verified_opening", "root", front.speech)
                    trace.update(route="verified_front_door", superseded_route="repair",
                                 retrieved=["front:" + front.key], front_family=front.family,
                                 covered=[0], unhandled=[])
                    return front.speech, trace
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
            if move.act == "detail" and move.key in STORIES:
                self._last_story = move.key
                self._story_tellings[move.key] = self._story_tellings.get(move.key, 0) + 1
        trace.update(route="public_thread",superseded_route="repair",
                     reason="actual spoken public thread continuation",
                     retrieved=["thread:"+move.key+":"+move.act],
                     thread_kind=move.thread.kind,thread_key=move.key,thread_act=move.act,
                     covered=[0],unhandled=[])
        if front:
            trace.update(route="verified_front_door", retrieved=["front:" + front.key], front_family=front.family)
        if generalized:
            trace.update(dialogue_act=move.act, dialogue_method="licensed authored card")
        return move.speech,trace

    def _turn_native(self, text):
        raw = text.strip()
        previous = self.history[-1][1] if self.history else ""
        focus, self.grounding_focus = self.grounding_focus, None
        card, self.grounding_card = self.grounding_card, None
        old_quality, self.quality_focus = self.quality_focus, None
        reply, trace = super(SensoryInquiryMixin, self).turn(text)
        self.grounding_card = verified_card(reply, trace)
        self.quality_focus = quality_existing(reply, trace)
        # Topic hypotheses are independent of the selected conversational act.
        # Do not annotate identity, privacy or other guarded interactions.
        if trace.get("route") in {"repair","opinion500","habit","grounded_public","quality_public","ordinary_reaction","initiative"} and not any(
                any(mark in key for mark in ("privacy","loss","parting","family_news","concern"))
                for key in trace.get("retrieved", [])):
            topics = recognize_topic(raw)
            if topics:
                trace["topic_hypotheses"] = [
                    {"key": t.key, "group": t.group, "score": round(t.score, 4)}
                    for t in topics]
        # A greeting or harmless practical exchange may leave an independent
        # question unresolved. Never override a successful private or guarded route.
        if trace.get("calls") == 0 and trace.get("route") == "habit" and trace.get("unhandled") and not trace.get("segment_basis") and safe(raw):
            if not any(any(k in key for k in ("privacy", "loss", "parting", "family_news", "concern")) for key in trace.get("retrieved", [])):
                parts = clauses(raw)
                omitted = [i for i in trace["unhandled"] if i < len(parts) and parts[i].endswith("?")]
                move = quality_propose(raw, {s for _,s in self.history[-7:-1]}, indexes=omitted) if omitted else None
                if move and self.history and self.history[-1] == (raw,reply):
                    covered = sorted(set(trace.get("covered", [])) | set(move.covered))
                    remaining = [i for i in range(len(parts)) if i not in covered]
                    if not any(parts[i].endswith("?") for i in remaining):
                        for suffix in (" I can't answer that question as it stands.", " I haven't an answer to the other question.", " As to the other question, I haven't an answer for you."):
                            if reply.endswith(suffix):
                                reply = reply[:-len(suffix)]
                                break
                    spoken = reply + " " + move.speech
                    self.history[-1] = (raw,spoken)
                    self.quality_focus = move.focus
                    trace.update(route="quality_completion", superseded_route="habit", covered=covered,
                                 unhandled=remaining, reaction_partial=bool(remaining),
                                 retrieved=list(trace.get("retrieved", [])) + ["quality:"+k for k in move.keys])
                    return spoken, trace
        if trace.get("route") != "repair" or trace.get("calls") != 0:
            return reply, trace
        if not self.history or self.history[-1] != (raw, reply):
            return reply, trace
        recent = {s for _, s in self.history[-7:-1]}
        move = None
        reciprocal = quality_reciprocal(raw, previous, recent)
        if reciprocal:
            hits = ()
        elif self.public_competition:
            hits, move, audit = choose_public(raw, previous, focus, card, recent)
            trace['public_candidates'] = audit
        else:
            hits = ground_public(raw, previous, focus, card)
            if not hits and safe(raw):
                narrated = interpret_narration(raw, previous, focus)
                if narrated:
                    hits = (Hit("narration:" + narrated.relation, narrated.speech,
                                Focus("narration:" + narrated.relation, narrated.subject, narrated.speech, narrated.stage),
                                act="question" if raw.rstrip().endswith("?") else "statement"),)
            if not hits:
                move = donor_propose(raw, recent)
        if not hits:
            if not move:
                quality = reciprocal or quality_propose(raw, {s for _,s in self.history[-7:-1]}, previous, old_quality)
                if not quality:
                    hits = semantic_discussion(raw, recent)
                    if not hits:
                        return reply, trace
                    hit = hits[0]
                    self.history[-1] = (raw, hit.speech)
                    self.grounding_card = self.bank_topic = hit.card
                    self.bank_used.clear()
                    self.access_repairs = 0
                    self.access_focus = None
                    trace.update(route="grounded_public", superseded_route="repair",
                                 reason="public semantic topic discussion",
                                 retrieved=["grounding:semantic_discussion:"+hit.card],
                                 covered=[0], unhandled=[], grounding_acts=["question"],
                                 grounding_provenance="authored public opinion")
                    return hit.speech, trace
                spoken = quality.speech
                parts = clauses(raw)
                if any(parts[i].endswith("?") for i in quality.unhandled):
                    spoken += " I haven't an answer to your other question."
                self.history[-1] = (raw,spoken)
                self.quality_focus = quality.focus
                self.access_repairs = 0
                self.access_focus = None
                trace.update(route="quality_public", superseded_route="repair",
                             reason="reciprocal question grounded in actual preceding speech" if reciprocal else "direct public judgment or licensed rejoinder", retrieved=["quality:"+k for k in quality.keys],
                             reciprocal_question=bool(reciprocal),
                             covered=list(quality.covered), unhandled=list(quality.unhandled), reaction_partial=bool(quality.unhandled))
                return spoken, trace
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
