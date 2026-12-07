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

class LiveConversation:
    def __init__(self, visit, idle_seconds=45.0):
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
        return event

    def receive(self,text,now):
        now=self._time(now)
        raw=text.strip()
        if not raw or len(raw)>1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        self.last_activity=now
        self.idle_spoken=False
        boundary=inspect_identity(raw)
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
        if _QUIET.fullmatch(raw):
            self.quiet=True
        elif not boundary:
            self.quiet=False
        # Even after a conversation about shared interests, this boundary
        # is reapplied every turn; no collaboration grants future authority.
        repeated=bool(boundary and self.visit.friction>=3)
        reply,trace=self.visit.turn(raw)
        if repeated and trace.get("route")=="identity_boundary":
            self.visit.history[-1]=(raw,"")
            trace={**trace,"public":False,"reason":"repeated coercion; no further reply"}
            event=SocialEvent("silence",raw,None,trace)
        else:
            event=SocialEvent("visitor_turn",raw,reply,{**trace,"public":True})
        if _PARTING.search(raw) and not boundary and "?" not in raw:
            self.active=False
            self.quiet=True
        return self._record(event)

    def poll(self,now):
        now=self._time(now)
        if not self.active or self.quiet or self.idle_spoken or self.last_activity is None:
            return None
        # An unanswered question is given extra room, not repeated.
        factor=2 if self.last_speech and self.last_speech.endswith("?") else 1
        if now-self.last_activity<self.idle_seconds*factor:
            return None
        self.idle_spoken=True
        if self.visit.friction>=2:
            return None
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
