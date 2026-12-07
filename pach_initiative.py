"""Authored conversational initiatives. No scheduler, inference or invented visitor facts."""
from pathlib import Path
import json
import re

PATH=Path(__file__).resolve().parent/"authored"/"initiative_threads.json"
THREADS=tuple(json.loads(PATH.read_text(encoding="utf-8")))
BY_TOPIC={r["topic"]:r for r in THREADS}
if len(BY_TOPIC)!=len(THREADS):
    raise ValueError("duplicate initiative topic")
if any(not all(isinstance(r[k],str) and r[k].strip() for k in
               ("id","topic","opening","interest","reason","challenge","ending")) for r in THREADS):
    raise ValueError("empty initiative speech")
LOCAL=tuple((r["id"],r["topic"],re.compile(r["pattern"],re.I),r["reply"]) for r in json.loads((PATH.parent/"initiative_local.json").read_text(encoding="utf-8")))
if any(topic not in BY_TOPIC for _,topic,_,_ in LOCAL):
    raise ValueError("unknown initiative local topic")
INVITE=re.compile(r"(?:choose a subject|you choose|your turn to choose|what (?:would you like|do you want|would you care) to talk about|what shall we discuss|the conversation is yours|i have nothing else to say|i'm at a loss for a subject|tell me something interesting|say something interesting)",re.I)
CHANGE=re.compile(r"(?:can we change (?:the )?subject|let(?:'s| us) talk about something else|another subject(?: please)?|something else(?: please)?|let(?:'s| us) discuss something else)",re.I)
INTEREST=re.compile(r"(?:interesting|how interesting|how very interesting|that's interesting|that is interesting|really|go on|do go on|tell me more|what happened next|and then|what else|i see|quite|indeed|i hadn't thought of that)",re.I)
WHY=re.compile(r"(?:why|why is that|how so|what do you mean|why do you say that|what makes you say that)",re.I)
CHALLENGE=re.compile(r"(?:i disagree(?: with you)?|i don't agree(?: with you)?|i do not agree(?: with you)?|i'm not convinced|i am not convinced|surely not|i'm not so sure|i am not so sure)",re.I)
DECLINE=re.compile(r"(?:i(?:'d| would) rather not(?: discuss (?:that|it))?|not that subject(?: please)?|i(?:'m| am) not interested(?: in (?:that|it))?|never mind|(?:please )?(?:leave|drop) (?:it|that|the subject)|let(?:'s| us) (?:leave|drop) (?:it|that|the subject)|you(?:'ve| have) told me that before)",re.I)
# Weak backchannels do not by themselves license unsolicited topic changes.
# They can develop the current public topic once per visit.
SOFT=re.compile(r"(?:interesting|how interesting|that's interesting|that is interesting|i see|really|indeed)",re.I)

def inventory():
    return {"initiative_openings":len(THREADS),"initiative_local_branches":len(THREADS)*4,"initiative_specific_rejoinders":len(LOCAL)}

class Initiative:
    def __init__(self):
        self.active=None
        self.used=set()
        self.declined=set()
        self.acts=set()
        self.soft_used=set()
    def clear(self):
        self.active=None
        self.acts.clear()
    def emit(self,visit,raw,row,act,line,start):
        visit.bank_topic=visit.film_active=visit.habit=visit.ordinary_topic=None
        visit.reference_focus=visit.observations=visit.dispute=visit._last_gambit=None
        visit.private_focus=None
        visit.private_depth=0
        visit._social_focus=None
        visit.archive_recall.clear()
        visit._quiet_available=False
        visit._used_followups.clear()
        reply,trace=visit._emit(raw,line,None,"authored conversational initiative",start)
        trace.update(route="initiative",retrieved=["initiative:"+row["topic"]+":"+act] if row else [],
                     initiative_act=act,covered=[0],unhandled=[])
        return reply,trace
    def handle(self,visit,raw,body,previous,depth,start,bank):
        old=self.active
        if old and DECLINE.fullmatch(body):
            self.declined.add(old["topic"])
            self.clear()
            return self.emit(visit,raw,old,"decline","Very well. We needn't stay with it.",start)
        if INVITE.fullmatch(body) or CHANGE.fullmatch(body):
            if CHANGE.fullmatch(body) and old:
                self.declined.add(old["topic"])
            self.clear()
            excluded=self.used|self.declined|visit._blocked
            if previous:
                excluded=excluded|{previous.id}
            row=next((r for r in THREADS if r["topic"] not in excluded and bank[r["topic"]].gate==0),None)
            if row:
                self.used.add(row["topic"])
                self.active=row
                return self.emit(visit,raw,row,"opening",row["opening"],start)
            return self.emit(visit,raw,None,"exhausted","We have covered a remarkable amount of ground. I should be quite content to sit for a little while.",start)
        if old:
            for ident,topic,pattern,line in LOCAL:
                if topic==old["topic"] and ident not in self.acts and pattern.fullmatch(body):
                    self.acts.add(ident)
                    return self.emit(visit,raw,old,ident,line,start)
            act="interest" if INTEREST.fullmatch(body) else "reason" if WHY.fullmatch(body) else "challenge" if CHALLENGE.fullmatch(body) else None
            if act:
                if act not in self.acts:
                    self.acts.add(act)
                    return self.emit(visit,raw,old,act,old[act],start)
                self.clear()
                return self.emit(visit,raw,old,"ending",old["ending"],start)
            self.clear()
            return None
        if (previous and previous.gate==0 and previous.id in BY_TOPIC and
            previous.id not in self.soft_used and previous.id not in visit._blocked
            and previous.id not in self.declined and SOFT.fullmatch(body)):
            row=BY_TOPIC[previous.id]
            self.soft_used.add(previous.id)
            self.active=row
            self.used.add(previous.id)
            self.acts.add("interest")
            return self.emit(visit,raw,row,"interest",row["interest"],start)
        return None
