"""Small discourse layer with source-attributed reports and bounded pattern induction.

No generic text completion, neural inference, or ungrounded assertions. This
recognizes selected ordinary clauses, remembers their source, learns a reusable
verb frame from distinct examples, and chooses context-sensitive speech acts.
"""
import re
from dialogue import clean, norm, entity, phrase

# Closed seed lexicon, not a claim of unrestricted syntactic analysis.
ACTION={
    "brought":("bring","brought"), "found":("find","found"), "lost":("lose","lost"),
    "wrote":("write","wrote"), "sent":("send","sent"), "read":("read","read"),
    "finished":("finish","finished"), "made":("make","made"), "bought":("buy","bought"),
    "repaired":("repair","repaired"), "measured":("measure","measured"),
    "recorded":("record","recorded"), "noticed":("notice","noticed"),
    "borrowed":("borrow","borrowed"), "returned":("return","returned"),
    "discovered":("discover","discovered"), "checked":("check","checked"),
    "corrected":("correct","corrected"), "prepared":("prepare","prepared"),
    "ordered":("order","ordered"), "visited":("visit","visited"),
}
STOP={"a","an","the","of","to","in","on","at","with","and","or","it","is","was","for","this","that","my","your","our","their"}
def words(s):
    return set(re.findall(r"[a-z]+",s.casefold()))-STOP
def safe_object(s):
    return 0<len(s)<=160 and len(s.split())<=18 and not re.search(r"\b(?:not|never|perhaps|maybe|might|could|if|unless|because|although|allegedly|supposedly)\b",s,re.I) and bool(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9' ,\-]*",s))

class Discourse:
    def __init__(self,d):
        self.d=d
        self.db=d.db
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS discourse_reports(speaker TEXT NOT NULL, verb TEXT NOT NULL, object TEXT NOT NULL,
            source_turn INTEGER PRIMARY KEY REFERENCES turns(id), event_id TEXT, hits INTEGER NOT NULL DEFAULT 0);
        CREATE INDEX IF NOT EXISTS discourse_partner_verb ON discourse_reports(speaker,verb);
        CREATE TABLE IF NOT EXISTS discourse_patterns(verb TEXT PRIMARY KEY, source_turn INTEGER NOT NULL REFERENCES turns(id), hits INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS discourse_context(speaker TEXT PRIMARY KEY, event_id TEXT, kind TEXT NOT NULL, topic TEXT NOT NULL);
        """)
    def emit(self,text,speaker,event,origin,reply,rule,learned=False):
        return self.d.language.record(text,speaker,event,origin,reply,"discourse:"+rule,learned)
    def context(self,speaker,event):
        r=self.db.execute("SELECT * FROM discourse_context WHERE speaker=?",(speaker,)).fetchone()
        return r if r and r["event_id"]==event else None
    def set_context(self,speaker,event,kind,topic):
        self.db.execute("INSERT INTO discourse_context VALUES(?,?,?,?) ON CONFLICT(speaker) DO UPDATE SET event_id=excluded.event_id,kind=excluded.kind,topic=excluded.topic",(speaker,event,kind,topic))
    def record_report(self,text,speaker,event,origin,verb,obj,past):
        reflected=self.d.language.reflect(obj)
        prior=self.db.execute("SELECT object FROM discourse_reports WHERE speaker=? AND verb=? ORDER BY source_turn DESC LIMIT 1",(speaker,verb)).fetchone()
        if prior and norm(prior[0])==norm(obj):
            reply=self.d.pick((f"Yes, you mentioned {reflected}. What has happened since?",f"I remember you telling me about {reflected}."),speaker)
        elif verb=="bring":
            reply=self.d.pick((f"May I ask what you intend to do with {reflected}?",f"Very well. What would you like me to notice about {reflected}?"),speaker)
        elif verb=="lose":
            reply=self.d.pick((f"Where did you last see {reflected}?",f"Do you have any idea what became of {reflected}?"),speaker)
        elif verb in {"find","discover","notice"}:
            reply=self.d.pick((f"How did you come to notice {reflected}?",f"Interesting. What struck you about {reflected}?"),speaker)
        elif verb in {"write","read","send"}:
            reply=self.d.pick((f"What did you make of {reflected}?",f"Tell me a little more about {reflected}."),speaker)
        else:
            reply=self.d.pick((f"How did that go?",f"And what did you discover in doing so?",f"Was there anything unexpected about {reflected}?"),speaker)
        turn=self.emit(text,speaker,event,origin,reply,"report")
        if self.d.learn:
            self.db.execute("INSERT INTO discourse_reports(speaker,verb,object,source_turn,event_id) VALUES(?,?,?,?,?)",(speaker,verb,obj,turn,event))
            n=self.db.execute("SELECT count(DISTINCT lower(object)),count(DISTINCT speaker) FROM discourse_reports WHERE verb=?",(verb,)).fetchone()
            if n[0]>=2 and n[1]>=2:
                self.db.execute("INSERT OR IGNORE INTO discourse_patterns(verb,source_turn) VALUES(?,?)",(verb,turn))
            self.db.execute("UPDATE turns SET learned=1 WHERE id=?",(turn,))
        self.set_context(speaker,event,"report",reflected)
        return reply
    def handle(self,text,speaker,event,origin):
        q=clean(text)
        with self.db:
            # Context must belong to this person and encounter, and only the immediately
            # previous discourse turn may license an elliptical follow-up.
            ctx=self.context(speaker,event)
            last=self.db.execute("SELECT rule_id FROM turns WHERE speaker=? ORDER BY id DESC LIMIT 1",(speaker,)).fetchone()
            self.db.execute("DELETE FROM discourse_context WHERE speaker=?",(speaker,))
            if ctx and last and last[0].startswith("discourse:") and re.fullmatch(r"(?:why|why do you ask|what do you mean|how so|what about it)",q,re.I):
                reply=f"Because you mentioned {ctx['topic']}. I would like to understand it rather than make assumptions."
                self.emit(text,speaker,event,origin,reply,"rejoinder")
                return reply
            # Exact action recall has priority. Unknown actions are not invented.
            ask=re.fullmatch(r"(?:what did I|do you remember what I) ([a-z]+)",q,re.I)
            if ask:
                verb=ask[1].lower()
                if verb in ACTION: verb=ACTION[verb][0]
                row=self.db.execute("SELECT * FROM discourse_reports WHERE speaker=? AND verb=? ORDER BY source_turn DESC LIMIT 1",(speaker,verb)).fetchone()
                if row:
                    past=next(v[1] for v in ACTION.values() if v[0]==verb)
                    reply=f"You told me that you {past} {self.d.language.reflect(row['object'])}."
                    self.db.execute("UPDATE discourse_reports SET hits=hits+1 WHERE source_turn=?",(row["source_turn"],))
                    self.db.execute("UPDATE discourse_patterns SET hits=hits+1 WHERE verb=?",(verb,))
                    self.emit(text,speaker,event,origin,reply,"action-recall")
                    return reply
                if verb in {v[0] for v in ACTION.values()}:
                    reply=f"I don't recall what you did in that respect. Will you remind me?"
                    self.emit(text,speaker,event,origin,reply,"action-unknown")
                    return reply
            # Generalize an observed action frame to a named third party only after
            # two different people supplied different objects for that verb.
            third=re.fullmatch(r"what did (.+?) ([a-z]+)",q,re.I)
            if third and third[1].lower() not in {"i","you","he","she","it","we","they"}:
                name,verb=third[1],third[2].lower()
                if self.db.execute("SELECT 1 FROM discourse_patterns WHERE verb=?",(verb,)).fetchone():
                    row=self.db.execute("SELECT * FROM discourse_reports WHERE speaker=? COLLATE NOCASE AND verb=? ORDER BY source_turn DESC LIMIT 1",(name,verb)).fetchone()
                    if row:
                        past=next(v[1] for v in ACTION.values() if v[0]==verb)
                        obj=row["object"]
                        # Do not reassign possessives from another speaker.
                        if re.search(r"\b(?:my|our|your|me|you)\b",obj,re.I):
                            reply=f"{row['speaker']} told me about it, but I should ask them to clarify the details."
                        else:
                            reply=f"{row['speaker']} told me that they {past} {obj}."
                        self.db.execute("UPDATE discourse_reports SET hits=hits+1 WHERE source_turn=?",(row["source_turn"],))
                    else:
                        reply=f"I haven't been told what {name} did. Do you know?"
                    self.db.execute("UPDATE discourse_patterns SET hits=hits+1 WHERE verb=?",(verb,))
                    self.emit(text,speaker,event,origin,reply,"productive-action")
                    return reply
            statement=re.fullmatch(r"I (?:have )?([a-z]+) (.+)",q,re.I)
            if statement and not text.endswith("?") and statement[1].lower() in ACTION and safe_object(statement[2]):
                verb,past=ACTION[statement[1].lower()]
                return self.record_report(text,speaker,event,origin,verb,statement[2],past)
            # Retrieval through a topic rather than exact key. Same-partner only,
            # at least two informative shared words, no inference from silence.
            topic=re.fullmatch(r"(?:what did I tell you about|do you recall our conversation about|do you remember what I said about) (.+)",q,re.I)
            if topic:
                query=words(topic[1])
                candidates=[]
                for r in self.db.execute("SELECT * FROM discourse_reports WHERE speaker=?",(speaker,)):
                    overlap=query & words(r["object"])
                    if len(overlap)>=2: candidates.append((len(overlap),r["source_turn"],r))
                if candidates:
                    row=max(candidates,key=lambda x:(x[0],x[1]))[2]
                    past=next(v[1] for v in ACTION.values() if v[0]==row["verb"])
                    reply=f"You told me that you {past} {self.d.language.reflect(row['object'])}. Is that the matter you mean?"
                    self.db.execute("UPDATE discourse_reports SET hits=hits+1 WHERE source_turn=?",(row["source_turn"],))
                    self.emit(text,speaker,event,origin,reply,"topic-recall")
                    return reply
            # Speech acts, not claims that we understand every proposition.
            acts=[
                (r"(?:I think|I suspect|I believe|I suppose) (.+)",("What leads you to that conclusion?","What makes you suspect that?","Have you any evidence for it?"),"opinion"),
                (r"(?:I have an idea|I have a question|I wish to ask you something)",("Go on. I am listening.","What is it?"),"invitation"),
                (r"(?:I would like|I want|I wish) (.+)",("What has prompted that wish?","What do you have in mind?"),"desire"),
                (r"(?:I cannot|I can't|I could not) (.+)",("What is preventing you?","What seems to be the difficulty?"),"difficulty"),
                (r"(?:I am|I'm) (?:rather |quite |very )?(?:tired|weary|cold|hungry|thirsty)",("Then perhaps we should attend to that before continuing.","We needn't carry on at once."),"condition"),
                (r"(?:I am sorry|I'm sorry|forgive me|pardon me)",("Think no more of it.","Very well. Shall we continue?"),"apology"),
                (r"(?:may I|could I|shall I) (.+)",("What would that involve?","What do you propose?"),"request"),
                (r"(?:we ought to|we should|perhaps we should|let us) (.+)",("What do you expect that will accomplish?","What would be the first step?"),"proposal"),
                (r"(?:I don't understand|I do not understand|I didn't understand)(?: .+)?",("Which part is unclear?","I shall try to be more precise. What troubles you?"),"repair"),
                (r"(?:the|a|an) (.+?) (?:was|were|has been|had been) (.+)",("What brought that about?","Was that what you expected?"),"event-report"),
            ]
            for pattern,choices,kind in acts:
                hit=re.fullmatch(pattern,q,re.I)
                if hit:
                    reply=self.d.pick(choices,speaker)
                    self.emit(text,speaker,event,origin,reply,kind)
                    if hit.lastindex and safe_object(hit[1]):
                        self.set_context(speaker,event,kind,self.d.language.reflect(hit[1]))
                    return reply
        return None
