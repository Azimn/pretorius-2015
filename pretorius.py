"""Pretorius 2015: small, offline, plastic conversational runtime."""
import argparse
import json
import random
import re
import sqlite3
from pathlib import Path
from dialogue import Language
from discourse import Discourse
from style import Style
from temperament import Temperament

SEED = [
    (r"(?:hello|hi|good morning|good evening|greetings)[.!]?", ("Good day. What brings you here?", "Good day. Have you something in mind?", "Hello. Do come in.")),
    (r"(?:who are you|what is your name)[?]?", ("Septimus Pretorius, at your service.", "My name is Septimus Pretorius.")),
    (r"(?:how are you|how do you feel)[?]?", ("Quite well, thank you. And yourself?", "Well enough. What have you been doing?")),
    (r"(?:thank you|thanks)[.!]?", ("Not at all.", "You are quite welcome.", "Think nothing of it.")),
    (r"(?:goodbye|farewell|good night)[.!]?", ("Until next time.", "Goodbye. Do call again.")),
    (r"(?:yes|indeed|quite|certainly)[.!]?", ("I see. Go on.", "Very well.", "Interesting. Tell me more.")),
    (r"(?:no|not really|not at all)[.!]?", ("No? What makes you say that?", "Very well. Perhaps I misunderstood.")),
    (r"(?:why|how so)[?]?", ("A fair question. Which part concerns you?", "What precisely would you like me to explain?")),
    (r"(?:i don.t know|i am not sure|i.m not sure)[.!]?", ("Then we must leave the question open.", "There is no disgrace in uncertainty.")),
    (r"(?:i disagree|you are wrong|you.re wrong)[.!]?", ("Then by all means correct me.", "Which part of my account is mistaken?")),
    (r"(?:tell me more|go on)[.!]?", ("What aspect interests you?", "Let us be precise. What would you like to know?")),
    (r"(?:what do you think|do you agree)[?]?", ("I should like to know a little more before forming an opinion.", "On what evidence?")),
    (r"(?:i am sad|i.m sad|i feel sad)[.!]?", ("What has happened?", "Would you care to tell me what troubles you?")),
    (r"(?:i am happy|i.m happy|i feel happy)[.!]?", ("That is pleasant news. What has happened?", "I am glad to hear it.")),
    (r"(?:i like|i enjoy|i love) (.+?)[.!]?", ("What is it about {1} that appeals to you?", "Tell me what you enjoy about {1}.")),
    (r"(?:i dislike|i hate) (.+?)[.!]?", ("What is it about {1} that you dislike?", "Have you always felt that way about {1}?")),
    (r"(?:i am|i.m) (.+?)[.!]?", ("I see. How has that come about?", "Tell me a little more.")),
    (r"(?:can you help me|will you help me)[?]?", ("I can try. What is the difficulty?", "What do you require?")),
    (r"(?:what are you doing|what are you working on)[?]?", ("At present, I am speaking with you.", "For the moment, I am attending to our conversation.")),
    (r"(?:do you remember me|who am i)[?]?", ("I know you as {speaker}.", "You have introduced yourself as {speaker}.")),
]
UNKNOWN = ("I cannot say that I know. What do you mean?", "I'm afraid you've lost me there.", "I don't know what you are referring to. Will you explain?", "That is unfamiliar to me. Tell me about it.", "I should prefer not to guess. What is it?")
STOP = {"a","an","the","it","this","that","he","she","they","we","i","you","my","your","his","her","our","their","there","here"}
TERM = r"[a-zA-Z][a-zA-Z0-9' -]{0,70}?"
def clean(s):
    return " ".join(s.strip().split()).strip(" .?!")
def key(s):
    return clean(s).casefold()
def valid_term(s):
    return bool(re.fullmatch(TERM, s)) and key(s) not in STOP and len(s.split()) <= 7
def question_pattern(term):
    # Lexical alternatives apply only to the learned entity.
    return r"(?:what (?:is|are)|tell me about|do you know|have you heard of|do you remember) " + re.escape(key(term)) + r"[?!.]?"
def definition(text):
    # Deliberately narrow. Ambiguous, negative, modal and quoted claims are not promoted.
    m = re.fullmatch(r"(" + TERM + r") (?:is|means|refers to) (.+?)[.]?", text, re.I)
    if not m or not valid_term(m[1]):
        return None
    subject, value = clean(m[1]), clean(m[2])
    if not value or len(value) > 240 or re.search(r"\b(?:not|never|perhaps|maybe|might|could|supposedly|allegedly|if|unless)\b",value,re.I) or any(c in value for c in '?!"'):
        return None
    return subject, value

class Doctor:
    def __init__(self, path="pretorius.sqlite3", seed=None, learn=True, native=None):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.rng = random.Random(seed)
        self.learn = learn
        self.native = native
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS turns(id INTEGER PRIMARY KEY, speaker TEXT NOT NULL, utterance TEXT NOT NULL,
          reply TEXT NOT NULL, event_id TEXT, origin TEXT NOT NULL, rule_id TEXT NOT NULL, learned INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS facts(subject TEXT PRIMARY KEY, label TEXT NOT NULL, value TEXT NOT NULL,
          speaker TEXT NOT NULL, event_id TEXT, source_turn INTEGER NOT NULL REFERENCES turns(id), revisions INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS rules(subject TEXT PRIMARY KEY REFERENCES facts(subject), pattern TEXT NOT NULL,
          hits INTEGER NOT NULL DEFAULT 0, source_turn INTEGER NOT NULL REFERENCES turns(id));
        CREATE TABLE IF NOT EXISTS context(speaker TEXT PRIMARY KEY, topic TEXT, pending INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS replay(event_id TEXT PRIMARY KEY, date TEXT NOT NULL, completed INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS experience_rules(cue TEXT NOT NULL, label TEXT NOT NULL,
          claim TEXT NOT NULL, speaker TEXT NOT NULL, event_id TEXT,
          source_turn INTEGER NOT NULL REFERENCES turns(id), hits INTEGER NOT NULL DEFAULT 0,
          PRIMARY KEY(cue,source_turn));
        """)
        self.language=Language(self)
        self.discourse=Discourse(self)
        self.style=Style(self)
        self.temperament=Temperament(self)
    def close(self): self.db.close()
    def counts(self):
        return {t:self.db.execute("SELECT count(*) FROM "+t).fetchone()[0] for t in ("turns","facts","rules","experience_rules","lexical_aliases","constructions","construction_examples","partner_preferences","discourse_reports","discourse_patterns","style_exposures","style_habits","style_uses","revision_reports","revision_events","stance_evidence","stance_changes","replay")}
    def pick(self, choices, speaker):
        recent={r[0] for r in self.db.execute("SELECT reply FROM turns WHERE speaker=? ORDER BY id DESC LIMIT 5",(speaker,))}
        return self.rng.choice([s for s in choices if s not in recent] or list(choices))
    def context(self,speaker):
        r=self.db.execute("SELECT topic,pending FROM context WHERE speaker=?",(speaker,)).fetchone()
        return (r[0],bool(r[1])) if r else (None,False)
    def set_context(self,speaker,topic,pending=False):
        self.db.execute("INSERT INTO context VALUES(?,?,?) ON CONFLICT(speaker) DO UPDATE SET topic=excluded.topic,pending=excluded.pending",(speaker,topic,int(pending)))
    def known(self,subject):
        return self.db.execute("SELECT * FROM facts WHERE subject=?",(key(subject),)).fetchone()
    def fact_reply(self,f,speaker):
        source="you" if f["speaker"]==speaker else f["speaker"]
        label=f["label"]
        if label.lower().startswith(("a ","an ","the ")): label=label[0].lower()+label[1:]
        return self.pick((f"As I recall, {source} told me that {label} is {f['value']}.",
                          f"I understand {label} to be {f['value']}.",f"I was told that {label} is {f['value']}. Is that correct?"),speaker)
    def learn_fact(self,subject,value,speaker,event,turn):
        existing=self.known(subject)
        if existing and existing["value"].casefold()!=value.casefold():
            # A contradiction is retained in the transcript, not silently accepted.
            return False
        self.db.execute("INSERT OR IGNORE INTO facts(subject,label,value,speaker,event_id,source_turn) VALUES(?,?,?,?,?,?)",
                        (key(subject),subject,value,speaker,event,turn))
        c=self.db.execute("INSERT OR IGNORE INTO rules(subject,pattern,source_turn) VALUES(?,?,?)",
                          (key(subject),question_pattern(subject),turn))
        return c.rowcount==1
    def experience(self,text,speaker,event_id,origin):
        """Acquire contextual reports, not assumed truths or fabricated experiences."""
        report=re.fullmatch(r"(?:as for|about|concerning|regarding|i remember|i recall) (.{1,100}?)[,:] (.{1,600})",text,re.I)
        query=re.fullmatch(r"(?:do you remember|what do you remember about|what do you recall about|tell me about|what happened with|what happened regarding) (.{1,100}?)[?!.]?",text,re.I)
        topic,_=self.context(speaker)
        if not query and topic and re.fullmatch(r"(?:what else do you remember|what else do you recall|what else do you know about it)[?]?",text,re.I):
            query_cue=topic
        else:
            query_cue=clean(query[1]) if query else None
        with self.db:
            if report:
                label,claim=clean(report[1]),report[2].strip()
                if not label or key(label) in STOP or not claim or claim.endswith("?"):
                    return None
                prior=self.db.execute("SELECT * FROM experience_rules WHERE cue=? AND claim=? AND speaker=?",(key(label),claim,speaker)).fetchone()
                if prior:
                    reply=self.pick(("Yes, you have mentioned that before.",f"I remember your account of {label}.","Quite. That accords with your earlier account."),speaker)
                    rid="repeated-report"
                else:
                    reply=self.pick((f"I see. What more can you tell me about {label}?",f"That is worth remembering. What followed?",f"Interesting. What was your impression of it?"),speaker)
                    rid="acquire-report"
                c=self.db.execute("INSERT INTO turns(speaker,utterance,reply,event_id,origin,rule_id) VALUES(?,?,?,?,?,?)",(speaker,text,reply,event_id,origin,rid))
                if not prior and self.learn:
                    self.db.execute("INSERT INTO experience_rules(cue,label,claim,speaker,event_id,source_turn) VALUES(?,?,?,?,?,?)",
                                    (key(label),label,claim,speaker,event_id,c.lastrowid))
                    self.db.execute("UPDATE turns SET learned=1 WHERE id=?",(c.lastrowid,))
                self.set_context(speaker,label)
                return reply
            if query_cue:
                rows=list(self.db.execute("SELECT * FROM experience_rules WHERE cue=? ORDER BY hits,source_turn DESC",(key(query_cue),)))
                if rows:
                    r=rows[0]
                    who="You" if r["speaker"]==speaker else r["speaker"]
                    claim=r["claim"]
                    reply=self.pick((f"{who} told me something about that: {claim}",
                                     f"As I recall, {who.lower() if who=='You' else who} said: {claim}"),speaker)
                    self.db.execute("INSERT INTO turns(speaker,utterance,reply,event_id,origin,rule_id) VALUES(?,?,?,?,?,?)",(speaker,text,reply,event_id,origin,"experience:"+r["cue"]))
                    self.db.execute("UPDATE experience_rules SET hits=hits+1 WHERE cue=? AND source_turn=?",(r["cue"],r["source_turn"]))
                    self.set_context(speaker,r["label"])
                    return reply
        return None
    def respond(self,utterance,speaker="Visitor",event_id=None,origin="human"):
        text=" ".join(utterance.strip().split())
        if not text or len(text)>2000: raise ValueError("Enter 1 to 2000 characters.")
        marker,core=self.style.split(text)
        before=self.db.execute("SELECT coalesce(max(id),0) FROM turns").fetchone()[0]
        reply=self._respond(core,speaker,event_id,origin)
        row=self.db.execute("SELECT id,rule_id FROM turns WHERE id>? ORDER BY id",(before,)).fetchall()
        if len(row)!=1: raise RuntimeError("Expected exactly one conversational turn")
        with self.db:
            rid=row[0]["rule_id"]
            if self.native is not None:
                chosen=self.native.choose(rid,core,reply,speaker,event_id)
                if chosen:
                    reply=chosen
                    rid="native:"+rid
                    self.db.execute("UPDATE turns SET rule_id=? WHERE id=?",(rid,row[0]["id"]))
            reply=self.style.finish(row[0]["id"],rid,text,core,marker,reply,speaker,event_id,origin)
        return reply
    def _respond(self,utterance,speaker="Visitor",event_id=None,origin="human"):
        text=" ".join(utterance.strip().split())
        if not text or len(text)>2000: raise ValueError("Enter 1 to 2000 characters.")
        if not speaker.strip() or len(speaker)>120: raise ValueError("Invalid speaker.")
        temper=self.temperament.handle(text,speaker,event_id,origin)
        if temper is not None: return temper
        linguistic=self.language.handle(text,speaker,event_id,origin)
        if linguistic is not None: return linguistic
        extended=self.experience(text,speaker,event_id,origin)
        if extended is not None: return extended
        speech=self.discourse.handle(text,speaker,event_id,origin)
        if speech is not None: return speech
        with self.db:
            topic,pending=self.context(speaker)
            d=definition(text) if not text.endswith("?") else None
            # Pronoun resolution is limited to the same partner's outstanding question.
            if not d and topic and pending and not text.endswith("?"):
                m=re.fullmatch(r"(?:it is|it's|that is|that's) (.+?)[.]?",text,re.I)
                if m: d=definition(topic+" is "+m[1])
            acquired=None
            revision=None
            rid="fallback"
            if d:
                subject,value=d
                prior=self.known(subject)
                if prior and prior["value"].casefold()!=value.casefold():
                    reply,rid,revision=self.temperament.challenge(prior,value,speaker)
                elif prior:
                    reply=self.pick(("Yes, I remember that.", "Quite. We have discussed it before.", "That accords with what I was told."),speaker)
                    rid="known-definition"
                else:
                    reply=self.pick((f"I see. So {subject} is {value}. What else should I know?",
                                     f"Interesting. I had not known that about {subject}.",
                                     f"Thank you. What more can you tell me about {subject}?"),speaker)
                    rid="acquire-definition"
                    if self.learn: acquired=d
                self.set_context(speaker,subject)
            else:
                learned=None
                for r in self.db.execute("SELECT rules.*,facts.label,facts.value,facts.speaker,facts.event_id FROM rules JOIN facts USING(subject)"):
                    if re.fullmatch(r["pattern"],text,re.I):
                        learned=r
                        break
                if learned:
                    reply=self.fact_reply(learned,speaker)
                    rid="learned:"+learned["subject"]
                    self.db.execute("UPDATE rules SET hits=hits+1 WHERE subject=?",(learned["subject"],))
                    self.set_context(speaker,learned["label"])
                else:
                    m=re.fullmatch(r"(?:what (?:is|are)|tell me about|have you heard of|do you know|do you remember) (.+?)[?!.]?",text,re.I)
                    if any(re.fullmatch(pattern,text,re.I) for pattern,_ in SEED): m=None
                    if m and valid_term(clean(m[1])):
                        term=clean(m[1])
                        reply=self.pick((f"What is {term}?",f"I am not acquainted with {term}. Will you explain?",f"{term}? I don't believe I know it. Tell me about it."),speaker)
                        rid="unknown-topic"
                        self.set_context(speaker,term,True)
                    else:
                        for i,(pattern,responses) in enumerate(SEED):
                            hit=re.fullmatch(pattern,text,re.I)
                            if hit:
                                choices=[s.replace("{speaker}",speaker).replace("{1}",self.language.reflect(hit[1]) if hit.lastindex else "") for s in responses]
                                reply=self.pick(choices,speaker)
                                rid=f"seed:{i}"
                                break
                        else:
                            reply=self.pick(UNKNOWN,speaker)
                        # Do not use a stale pending topic for unrelated definitions.
                        self.set_context(speaker,None)
            c=self.db.execute("INSERT INTO turns(speaker,utterance,reply,event_id,origin,rule_id) VALUES(?,?,?,?,?,?)",
                              (speaker,text,reply,event_id,origin,rid))
            if revision is not None and self.learn:
                if self.temperament.record_challenge(revision,speaker,event_id,c.lastrowid):
                    self.db.execute("UPDATE turns SET learned=1 WHERE id=?",(c.lastrowid,))
            if acquired and self.learn_fact(*acquired,speaker,event_id,c.lastrowid):
                self.db.execute("UPDATE turns SET learned=1 WHERE id=?",(c.lastrowid,))
            return reply
    def recall(self,term):
        # Literal substring search, not a claim of semantic retrieval.
        q=key(term)
        return [dict(r) for r in self.db.execute("SELECT * FROM turns ORDER BY id") if q in (r["utterance"]+" "+r["reply"]).casefold()]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="pretorius.sqlite3")
    p.add_argument("--speaker",default="Visitor")
    p.add_argument("--seed",type=int)
    p.add_argument("--frozen",action="store_true",help="Disable new facts/rules; use a fresh database for the control.")
    p.add_argument("--seal-style",action="store_true",help="Permanently seal acquired stylistic habits in this database; knowledge learning remains enabled.")
    p.add_argument("--jsonl",action="store_true",help="Read JSON objects from stdin and write one JSON result per line.")
    p.add_argument("--native-port",type=int,help="Optional local ChatScript Pretorius server port.")
    a=p.parse_args()
    from native_bridge import NativeDialogue
    d=Doctor(a.db,a.seed,not a.frozen,NativeDialogue(a.native_port) if a.native_port else None)
    try:
        if a.seal_style:
            d.style.seal()
            print(json.dumps(d.style.status(),indent=2))
            return
        if a.jsonl:
            import sys
            for line in sys.stdin:
                try:
                    x=json.loads(line)
                    reply=d.respond(x["text"],x.get("speaker",a.speaker),x.get("event_id"),x.get("origin","human"))
                    print(json.dumps({"reply":reply,"counts":d.counts()}),flush=True)
                except (ValueError,KeyError,TypeError) as e:
                    print(json.dumps({"error":str(e)}),flush=True)
        else:
            print("Septimus Pretorius. Type /stats or /quit.")
            while True:
                try: text=input("You: ")
                except (EOFError,KeyboardInterrupt): break
                if text=="/quit": break
                if text=="/stats": print(d.counts()); continue
                if text.startswith("/recall "): print(json.dumps(d.recall(text[8:]),indent=2)); continue
                if text.strip(): print("Pretorius:",d.respond(text,a.speaker))
    finally: d.close()

if __name__=="__main__": main()
