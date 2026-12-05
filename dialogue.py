"""Bounded productive language learning, without a generative model.

The seed grammar recognizes an open verb slot in capability statements.
Two independent examples license a new verb-specific question/rejoinder
construction. This is constrained analogical induction, not free grammar learning.
"""
import re

def clean(s):
    return " ".join(s.strip().split()).strip(" .?!")
def norm(s):
    return clean(s).casefold()
def entity(s):
    s=norm(s)
    return re.sub(r"^(?:a|an|the) ","",s)
def phrase(s):
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9' -]{0,80}",s)) and len(s.split())<=9
def personless(s):
    return entity(s) not in {"i","you","he","she","it","we","they","this","that","there","me","him","her","them","us"} and not re.search(r"\b(?:my|your|our|their|his|her)\b",s,re.I)
def safe_clause(s):
    return phrase(s) and not re.search(r"\b(?:not|never|perhaps|maybe|might|could|if|unless|but|and|or|because|which|who|that|allegedly|supposedly)\b",s,re.I)

class Language:
    def __init__(self,doctor):
        self.d=doctor
        self.db=doctor.db
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS lexical_aliases(alias TEXT PRIMARY KEY, target TEXT NOT NULL,
          source_turn INTEGER NOT NULL REFERENCES turns(id));
        CREATE TABLE IF NOT EXISTS construction_examples(subject TEXT NOT NULL, label TEXT NOT NULL,
          verb TEXT NOT NULL, object TEXT NOT NULL, speaker TEXT NOT NULL,
          source_turn INTEGER NOT NULL REFERENCES turns(id), PRIMARY KEY(subject,verb,object,speaker));
        CREATE TABLE IF NOT EXISTS constructions(verb TEXT PRIMARY KEY, source_turn INTEGER NOT NULL REFERENCES turns(id), hits INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS language_context(speaker TEXT PRIMARY KEY, subject TEXT NOT NULL, verb TEXT NOT NULL,
          label TEXT NOT NULL, event_id TEXT);
        CREATE TABLE IF NOT EXISTS partner_preferences(speaker TEXT NOT NULL, object TEXT NOT NULL, label TEXT NOT NULL,
          polarity TEXT NOT NULL, source_turn INTEGER NOT NULL REFERENCES turns(id), PRIMARY KEY(speaker,object));
        """)
    @staticmethod
    def reflect(s):
        # One pass avoids reversing the substitutions a second time.
        words={"my":"your","your":"my","me":"you","you":"me","mine":"yours","yours":"mine","our":"your","ours":"yours"}
        return re.sub(r"\b(?:my|your|me|you|mine|yours|our|ours)\b",lambda m:words[m[0].lower()],s,flags=re.I)
    def record(self,text,speaker,event,origin,reply,rule,learned=False):
        return self.db.execute("INSERT INTO turns(speaker,utterance,reply,event_id,origin,rule_id,learned) VALUES(?,?,?,?,?,?,?)",
            (speaker,text,reply,event,origin,rule,int(learned))).lastrowid
    def canonical(self,term):
        term=entity(term)
        visited=set()
        while term not in visited:
            visited.add(term)
            row=self.db.execute("SELECT target FROM lexical_aliases WHERE alias=?",(term,)).fetchone()
            if not row: return term
            term=row[0]
        return term
    def pending(self,speaker,event):
        r=self.db.execute("SELECT * FROM language_context WHERE speaker=?",(speaker,)).fetchone()
        return r if r and r["event_id"]==event else None
    def set_pending(self,speaker,subject,verb,label,event):
        self.db.execute("INSERT INTO language_context VALUES(?,?,?,?,?) ON CONFLICT(speaker) DO UPDATE SET subject=excluded.subject,verb=excluded.verb,label=excluded.label,event_id=excluded.event_id",
            (speaker,subject,verb,label,event))
    def clear_pending(self,speaker):
        self.db.execute("DELETE FROM language_context WHERE speaker=?",(speaker,))
    def example(self,text,speaker,event,origin,subject,label,verb,obj):
        # Only positive, bounded simple clauses are admitted; retain who supplied them.
        if not personless(label) or not safe_clause(obj): return None
        if label.lower().startswith(('a ','an ','the ')): label=label[0].lower()+label[1:]
        prior=list(self.db.execute("SELECT object FROM construction_examples WHERE subject=? AND verb=?",(subject,verb)))
        if prior and all(norm(r[0])!=norm(obj) for r in prior):
            reply=f"I was also told that {label} can {verb} {prior[0][0]}. Does it do both?"
        else:
            reply=self.d.pick((f"What makes {label} able to {verb} {obj}?",
                               f"Interesting. How does {label} {verb} {obj}?",
                               f"I see. Is there anything else {label} can {verb}?"),speaker)
        turn=self.record(text,speaker,event,origin,reply,"language:capability-example")
        if self.d.learn:
            c=self.db.execute("INSERT OR IGNORE INTO construction_examples VALUES(?,?,?,?,?,?)",
                (subject,label,verb,obj,speaker,turn))
            # Induction needs distinct entities AND distinct objects; one repeated fact cannot qualify.
            n=self.db.execute("SELECT count(DISTINCT subject),count(DISTINCT lower(object)) FROM construction_examples WHERE verb=?",(verb,)).fetchone()
            if n[0]>=2 and n[1]>=2:
                self.db.execute("INSERT OR IGNORE INTO constructions(verb,source_turn) VALUES(?,?)",(verb,turn))
            if c.rowcount:
                self.db.execute("UPDATE turns SET learned=1 WHERE id=?",(turn,))
        self.d.set_context(speaker,label)
        return reply
    def handle(self,text,speaker,event,origin):
        q=clean(text)
        with self.db:
            pending=self.pending(speaker,event)
            self.clear_pending(speaker)
            alias=re.fullmatch(r"(.+?) (?:is another name for|means the same as|is also called) (.+)",q,re.I)
            if alias and not text.endswith("?"):
                left,right=map(clean,alias.groups())
                if phrase(left) and phrase(right) and personless(left) and personless(right):
                    a,b=entity(left),self.canonical(right)
                    if a!=b:
                        prior=self.db.execute("SELECT target FROM lexical_aliases WHERE alias=?",(a,)).fetchone()
                        if prior and prior[0]!=b:
                            reply=f"I had understood {left} differently. Can you clarify?"
                            self.record(text,speaker,event,origin,reply,"language:alias-conflict")
                            return reply
                        reply=f"So {left} and {right} refer to the same thing. I see."
                        turn=self.record(text,speaker,event,origin,reply,"language:alias")
                        if self.d.learn:
                            c=self.db.execute("INSERT OR IGNORE INTO lexical_aliases VALUES(?,?,?)",(a,b,turn))
                            if c.rowcount: self.db.execute("UPDATE turns SET learned=1 WHERE id=?",(turn,))
                        return reply
            # Alias-aware paraphrases of definition questions.
            ask=re.fullmatch(r"(?:what is|what are|what's|what do you know about|what does .+? mean|tell me about|do you know|have you heard of) (.+)",q,re.I)
            # The 'what does X mean' form has a separate capture.
            meaning=re.fullmatch(r"what does (.+?) mean",q,re.I)
            term=clean(meaning[1] if meaning else ask[1]) if (meaning or ask) else None
            if term:
                target=self.canonical(term)
                if target!=entity(term) or q.lower().startswith(("what's ","what do you know about ","what does ")):
                    fact=self.d.known(target) or self.d.known("a "+target) or self.d.known("an "+target) or self.d.known("the "+target)
                    if fact:
                        reply=self.d.fact_reply(fact,speaker)
                        self.record(text,speaker,event,origin,reply,"language:lexical-recall")
                        self.d.set_context(speaker,fact["label"])
                        return reply
            # Learn partner preferences without copying them into Pretorius's identity.
            pref=re.fullmatch(r"I (prefer|like|enjoy|dislike|hate) (.+)",q,re.I)
            if pref and not text.endswith("?") and safe_clause(pref[2]):
                obj=clean(pref[2])
                polarity="dislike" if pref[1].lower() in {"dislike","hate"} else "like"
                prior=self.db.execute("SELECT polarity FROM partner_preferences WHERE speaker=? AND object=?",(speaker,norm(obj))).fetchone()
                if prior and prior[0]!=polarity:
                    reply=f"You mentioned a different opinion of {self.reflect(obj)} before. What changed?"
                else:
                    reply=self.d.pick((f"What is it about {self.reflect(obj)} that appeals to you?" if polarity=="like" else f"What is it about {self.reflect(obj)} that you dislike?",
                                       f"Have you always felt that way about {self.reflect(obj)}?"),speaker)
                turn=self.record(text,speaker,event,origin,reply,"language:preference")
                if self.d.learn:
                    self.db.execute("INSERT INTO partner_preferences VALUES(?,?,?,?,?) ON CONFLICT(speaker,object) DO UPDATE SET label=excluded.label,polarity=excluded.polarity,source_turn=excluded.source_turn",
                        (speaker,norm(obj),obj,polarity,turn))
                    self.db.execute("UPDATE turns SET learned=1 WHERE id=?",(turn,))
                return reply
            if re.fullmatch(r"(?:what do I (?:like|prefer|enjoy|dislike)|do you remember what I (?:like|prefer|enjoy|dislike))",q,re.I):
                polarity="dislike" if "dislike" in q.lower() else "like"
                row=self.db.execute("SELECT label FROM partner_preferences WHERE speaker=? AND polarity=? ORDER BY source_turn DESC LIMIT 1",(speaker,polarity)).fetchone()
                if row:
                    reply=f"You told me that you {polarity} {self.reflect(row[0])}."
                    self.record(text,speaker,event,origin,reply,"language:partner-recall")
                    return reply
            # A natural answer to our own outstanding question can supply the missing subject.
            cap=re.fullmatch(r"(.+?) can ([a-zA-Z]+) (.+)",q,re.I)
            if cap and not text.endswith("?"):
                label,verb,obj=clean(cap[1]),cap[2].lower(),clean(cap[3])
                if label.lower()=="it" and pending and pending["verb"]==verb:
                    label=pending["label"]
                if verb not in {'not','never','perhaps','maybe','possibly','hardly'} and phrase(label) and personless(label) and safe_clause(obj):
                    return self.example(text,speaker,event,origin,self.canonical(label),label,verb,obj)
            # Productive use: a learned verb licenses a new question about a previously unseen entity.
            capq=re.fullmatch(r"what can (.+?) ([a-zA-Z]+)",q,re.I)
            if capq:
                label,verb=clean(capq[1]),capq[2].lower()
                if phrase(label) and personless(label):
                    subject=self.canonical(label)
                    rows=list(self.db.execute("SELECT * FROM construction_examples WHERE subject=? AND verb=? ORDER BY source_turn DESC",(subject,verb)))
                    learned=self.db.execute("SELECT 1 FROM constructions WHERE verb=?",(verb,)).fetchone()
                    if rows:
                        row=rows[0]
                        who="you" if row["speaker"]==speaker else row["speaker"]
                        reply=f"As I recall, {who} said {label} can {verb} {row['object']}."
                    elif learned:
                        reply=self.d.pick((f"I don't know what {label} can {verb}. Can you tell me?",
                                           f"What does {label} have the capacity to {verb}? I am not familiar with it."),speaker)
                        self.set_pending(speaker,subject,verb,label,event)
                    else:
                        return None
                    if learned:
                        self.db.execute("UPDATE constructions SET hits=hits+1 WHERE verb=?",(verb,))
                    self.record(text,speaker,event,origin,reply,"language:productive-question" if learned else "language:example-recall")
                    return reply
            # Contextual repair instead of a generic claim to know why.
            if re.fullmatch(r"(?:why|why is that|how so)",q,re.I):
                last=self.db.execute("SELECT reply FROM turns WHERE speaker=? ORDER BY id DESC LIMIT 1",(speaker,)).fetchone()
                if last and last[0].endswith("?"):
                    reply=self.d.pick(("Because I would rather understand your meaning than presume it.",
                                      "I am asking so that I do not draw the wrong conclusion."),speaker)
                    self.record(text,speaker,event,origin,reply,"language:context-repair")
                    return reply
        return None
