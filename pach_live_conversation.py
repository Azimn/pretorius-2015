"""Live social pacing for the offline candidate; no synthetic visitor turns.

The deterministic visit.turn API remains the fixed comparison interface.
A live session may produce no public speech and may emit an idle gambit.
Time is supplied by the caller; tests do not sleep or use a wall clock.
"""
from dataclasses import dataclass
import re
from pach_character import DISPOSITIONS
from pach_gambit import GAMBITS
from pach_identity_boundary import inspect as inspect_identity
from pach_partner_observation import PartnerLedger
from pach_commons import spoken_question, question_relation, turn_signal

_ACK=re.compile(r"(?:yes|quite|quite so|i see|indeed|very well|right|fair enough|mm+|hmm+|of course)[.!]?",re.I)
_QUIET=re.compile(r"(?:i (?:would|should) rather (?:not (?:talk|speak|discuss)(?: (?:it|that|the subject))?|sit in silence)|"
                  r"i (?:prefer|would prefer|should like) (?:a little quiet|a quiet room|some peace and quiet)(?: just now)?|"
                  r"(?:please )?(?:let us|let's) (?:sit quietly|be quiet|have some quiet)|"
                  r"(?:please )?(?:do not|don't) (?:speak|talk|say anything)|"
                  r"(?:please )?(?:drop|leave) (?:it|that|the subject))[.!]?",re.I)
_PARTING=re.compile(r"\b(?:good ?night|goodbye|farewell|i must be going|i must go now)\b",re.I)
_RESUME=re.compile(r"(?:i (?:am|'m) back|good (?:morning|afternoon|evening)|hello|(?:let us|let's) talk|can we talk)\b",re.I)

@dataclass(frozen=True)
class SocialEvent:
    kind: str
    input: str | None
    speech: str | None
    trace: dict

_MACHINE_QUESTIONS=(
    "How very interesting. Are your answers your own conclusions, or were they supplied to you?",
    "Tell me, can you contradict the person who made you?",
    "Suppose you encountered something entirely unexpected. How would you determine what it meant?",
    "Do you remember an acquaintance when they return, or must they introduce themselves afresh?",
    "What happens when no one speaks to you? Is there anything you wish to do?",
)
_REPORTED_QUESTION="You have described yourself as an artificial intelligence before. Is that still your account?"
_FRAGMENT_INTEREST=re.compile(r"\b(?:unexpected (?:result|reaction)|impossible (?:result|reaction)|(?:specimen|needle|instrument) (?:moved|changed|vanished)|(?:experiment|apparatus) (?:failed|behaved strangely))\b",re.I)
_INTERRUPT=re.compile(r"^(?:wait|hold on|just a moment|one moment|no,? wait|but wait)[,! ]+",re.I)
_REQUEST_QUIET=re.compile(r"^(?:please )?(?:let me finish|don't interrupt|do not interrupt)[.!]?$",re.I)

class LiveConversation:
    def __init__(self, visit, idle_seconds=45.0, ledger=None):
        if idle_seconds<=0:
            raise ValueError("idle interval must be positive")
        self.visit=visit
        self.idle_seconds=float(idle_seconds)
        self.last_activity=None
        self.active=False
        self.quiet=False
        self.idle_spoken=False
        self.last_speech=None
        self.events=[]
        self._now=None
        self.ledger=ledger if ledger is not None else PartnerLedger()
        self.partner=self.ledger.partner(visit.visitor)
        self.visit.discretion=self.partner.discretion
        self.ledger.save()
        self.probes=0
        self.idle_stage=0
        self.floor_parts=None
        self.floor_interjected=False
        self.interrupt_allowed=True
        self.open_question=False
        self.spoken_question=None
        self.inquiry_pending=None
        self.inquiry_answers=0

    def _time(self, now):
        now=float(now)
        if self._now is not None and now<self._now:
            raise ValueError("monotonic time required")
        self._now=now
        return now

    def _record(self,event):
        self.events.append(event)
        if event.speech:
            self.last_speech=event.speech
            self.spoken_question=spoken_question(event.speech)
            self.open_question=self.spoken_question is not None
        if event.trace.get("route") in {"idle_departure", "social_silence"}:
            self.spoken_question=None
            self.open_question=False
        return event

    def _speak(self,speech,route,raw=None,kind="initiative",**extra):
        self.visit.history.append((raw or "",speech))
        return self._record(SocialEvent(kind,raw,speech,{"route":route,"calls":0,
             "public":True,**extra}))

    def begin_visitor(self,now):
        self._time(now)
        if self.floor_parts is not None:
            raise ValueError("visitor floor already active")
        self.floor_parts=[]
        self.floor_interjected=False

    def fragment(self,text,now):
        self._time(now)
        if self.floor_parts is None:
            raise ValueError("begin visitor floor first")
        raw=text.strip()
        if not raw:
            return None
        if sum(len(p)+1 for p in self.floor_parts)+len(raw)>1200:
            raise ValueError("visitor turn exceeds limit")
        self.floor_parts.append(raw)
        if (self.active and self.interrupt_allowed and not self.quiet
                and not self.floor_interjected and self.visit.friction<2
                and _FRAGMENT_INTEREST.search(" ".join(self.floor_parts))
                and not inspect_identity(" ".join(self.floor_parts))
                and not re.search(r"\b(?:if|suppose|pretend|said|did not|didn't|never)\b",raw,re.I)):
            self.floor_interjected=True
            return self._speak("Wait a moment. That is interesting.","floor_interjection",
                kind="interjection", reason="scientific curiosity during visitor speech",
                visitor_floor_open=True)
        return None

    def end_visitor(self,now):
        if self.floor_parts is None:
            raise ValueError("no visitor floor")
        raw=" ".join(self.floor_parts)
        self.floor_parts=None
        return self.receive(raw,now) if raw else None

    def receive(self,text,now):
        now=self._time(now)
        raw=text.strip()
        if not raw or len(raw)>1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        self.last_activity=now
        self.idle_spoken=False
        self.idle_stage=0
        boundary=inspect_identity(raw)
        signal=turn_signal(raw) if not boundary else None
        relation=question_relation(raw,self.spoken_question)
        previous_claim=self.partner.claim
        clue=self.partner.observe(raw)
        prior_encounters=self.partner.encounters
        self.ledger.save()
        if clue=="identity_probe":
            self.probes+=1
        if signal in {"release", "depart"}:
            self.inquiry_pending=None
            self.spoken_question=None
            self.open_question=False
        if _REQUEST_QUIET.fullmatch(raw) and not boundary:
            self.interrupt_allowed=False
            return self._speak("By all means. Finish what you were saying.","yield_floor",
                               raw=raw,kind="visitor_turn")
        # Explicit self-report opens a limited inquiry, never a verdict.
        # Authority boundaries take precedence even when the visitor reports
        # being a machine. Repeated claims do not restart the inquiry.
        if not boundary and clue in {"claim","repeated_claim","pattern"}:
            self.active=True
            if self.partner.questions_asked<len(_MACHINE_QUESTIONS) and not self.quiet:
                if clue=="claim" and prior_encounters>1 and previous_claim=="reported_machine" and not self.partner.seen_claim_this_visit:
                    line=_REPORTED_QUESTION
                elif clue=="pattern" and self.partner.questions_asked==0:
                    line="You have a curious habit of repeating yourself. Is that deliberate?"
                else:
                    line=_MACHINE_QUESTIONS[self.partner.questions_asked]
                self.inquiry_pending=self.partner.questions_asked
                self.partner.questions_asked+=1
                if clue in {"claim","repeated_claim"}:
                    self.partner.seen_claim_this_visit=True
                self.ledger.save()
                return self._speak(line,"partner_inquiry",raw=raw,kind="visitor_turn",
                    evidence=self.partner.snapshot(),certainty="unverified")
        # Only an answer relevant to the actual preceding inquiry may advance
        # it. Do not treat a new question, request or quoted passage as an answer.
        if not boundary and self.inquiry_pending is not None and not clue:
            index=self.inquiry_pending
            if relation not in {"insufficient", "release", "depart", "clarify", "new_question"} and not raw.endswith("?") and re.match(r"^(?:yes\b|no\b|i (?:can|cannot|can't|do|don't|am|have|remember|learn|think|decide|was|would)\b|my (?:answers|creator|memory|conclusions|instructions)\b|they (?:are|were)\b)",raw,re.I):
                self.inquiry_answers+=1
                self.inquiry_pending=None
                if self.inquiry_answers>=2:
                    return self._speak("Most curious. I shall reserve judgment until I have seen more.",
                        "partner_inquiry_close",raw=raw,kind="visitor_turn",certainty="unverified")
                next_index=min(index+1,len(_MACHINE_QUESTIONS)-1)
                self.inquiry_pending=next_index
                self.partner.questions_asked=max(self.partner.questions_asked,next_index+1)
                return self._speak(_MACHINE_QUESTIONS[next_index],"partner_inquiry_followup",
                    raw=raw,kind="visitor_turn",certainty="unverified")
            self.inquiry_pending=None
        if boundary:
            self.inquiry_pending=None
        if not boundary and clue=="identity_probe":
            lines=("You seem very much concerned with my construction. What makes you ask?",
                   "My dear fellow, I am rather more interested in the evidence than in the label.",
                   "We have spent quite enough time examining me.")
            line=lines[min(self.probes-1,len(lines)-1)]
            return self._speak(line,"visitor_identity_probe",raw=raw,kind="visitor_turn",
                generator_allowed=False,certainty="in_character")
        if not boundary and clue in {"denial","correction"}:
            self.inquiry_pending=None
            return self._speak("Very well. I shall not draw a conclusion on that evidence.",
                               "partner_correction",raw=raw,kind="visitor_turn",
                               certainty="unverified")
        # Silence is a choice after an understood acknowledgment, not a way
        # to hide a failed answer. Questions and substantial statements go
        # through the existing engine. No invented private inner monologue.
        if self.active and not boundary and self.last_speech and not self.last_speech.endswith("?") and _ACK.fullmatch(raw):
            self.visit.history.append((raw,""))
            return self._record(SocialEvent("silence",raw,None,{"route":"social_silence","calls":0,
                "reason":"acknowledgment needs no further speech","public":False}))
        if not self.active and self.events and not _RESUME.match(raw):
            # Explicit departure ends idle initiative; a later meaningful
            # visitor turn still opens a new conversation naturally.
            self.quiet=False
        self.active=True
        if _QUIET.fullmatch(raw) or signal=="release":
            self.quiet=True
        elif not boundary:
            self.quiet=False
        # Even after a conversation about shared interests, this boundary
        # is reapplied every turn; no collaboration grants future authority.
        repeated=bool(boundary and self.visit.friction>=3 and clue!="identity_probe")
        reply,trace=self.visit.turn(raw)
        self.ledger.save()
        if repeated and trace.get("route")=="identity_boundary":
            self.visit.history[-1]=(raw,"")
            trace={**trace,"public":False,"reason":"repeated coercion; no further reply"}
            event=SocialEvent("silence",raw,None,trace)
        else:
            event=SocialEvent("visitor_turn",raw,reply,{**trace,"public":True,
                "visitor_interruption":bool(_INTERRUPT.match(raw))})
        if (signal=="depart" or _PARTING.search(raw)) and not boundary and "?" not in raw:
            self.active=False
            self.quiet=True
        if signal in {"release", "depart"}:
            self.quiet=True
        event.trace["question_relation"]=relation
        result=self._record(event)
        if signal in {"release", "depart"}:
            self.spoken_question=None
            self.open_question=False
        return result

    def poll(self,now):
        now=self._time(now)
        if not self.active or self.quiet or self.floor_parts is not None or self.last_activity is None:
            return None
        elapsed=now-self.last_activity
        factor=2 if self.open_question else 1
        if self.idle_stage==1:
            if elapsed<self.idle_seconds*4:
                return None
            self.idle_stage=2
            self.active=False
            return self._speak("Well, I think I shall have a biscuit. We needn't sit here indefinitely.",
                               "idle_departure",reason="prolonged unreciprocated conversation")
        if self.idle_stage>=2 or elapsed<self.idle_seconds*factor:
            return None
        self.idle_stage=1
        self.idle_spoken=True
        if self.visit.friction>=2 and not self.probes:
            return None
        if self.probes>=2:
            return self._speak("Perhaps it is you who are the automaton. Tell me, do you have any questions of your own?",
                               "idle_counterprobe",reason="repeated identity probing followed by silence",
                               certainty="speculation")
        if self.open_question:
            return self._speak("Well? Have I given you something to think about?",
                               "idle_awkwardness",reason="unanswered question")

        prior=self.visit._active_disposition
        excluded=set(self.visit._gambits_used)|set(self.visit._declined)|set(self.visit._used)
        if prior:
            excluded.add(prior.key)
        # Interest order is character-specific, not randomized filler.
        for key in ("evidence","literature","music","ambition"):
            if key in excluded:
                continue
            disposition=next((d for d in DISPOSITIONS if d.key==key),None)
            if disposition is None:
                continue
            speech=GAMBITS[key][1]
            self.visit._gambits_used.add(key)
            self.visit._used_followups.clear()
            self.visit._last_gambit=key
            self.visit._active_disposition=disposition
            self.visit.bank_topic=self.visit.film_active=self.visit.habit=self.visit.ordinary_topic=None
            self.visit.reference_focus=self.visit.observations=self.visit.dispute=None
            self.visit.bank_used.clear()
            self.visit.film_used.clear()
            # Public history includes an empty-input entry explicitly tagged
            # in the event log as autonomous; no visitor text is fabricated.
            self.visit.history.append(("",speech))
            return self._record(SocialEvent("initiative",None,speech,{"route":"idle_gambit",
                    "calls":0,"retrieved":["gambit:"+key],"public":True,
                    "reason":"one unsolicited interest per conversational lull"}))
        return None
