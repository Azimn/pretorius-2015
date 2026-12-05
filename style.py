"""Developmental register acquisition, separated from ordinary knowledge learning.

A limited, reviewed register lexicon recognizes neutral discourse openings. It
does not preinstall them as habits. Each habit requires independent historical
exposures in compatible question contexts, and never learns from modern chat.
"""
import re

# Reviewed neutral openings, not a character-specific response bank. Only
# forms that preserve the force of an interrogative are eligible for reuse.
OPENINGS=("now then","well then","pray","let me see","if you please")
SURFACE={"now then":"Now then","well then":"Well then","pray":"Pray","let me see":"Let me see","if you please":"If you please"}
PREFIX=re.compile(r"^("+"|".join(map(re.escape,OPENINGS))+r"),\s+(.+)$",re.I)
WH=re.compile(r"^(?:what|why|how|where|when|which|who|whom)\b",re.I)
YN=re.compile(r"^(?:do|does|did|can|could|would|will|should|shall|may|is|are|was|were|have|has|had)\b",re.I)

def question_act(text):
    # Do not insert an opening into multiple sentences, quotations or answers.
    if not text.endswith("?") or re.search(r"[.!?]",text[:-1]): return None
    if WH.match(text): return "wh"
    if YN.match(text): return "yn"
    return None

def phase(date):
    if not isinstance(date,str) or not re.fullmatch(r"\d{4}-\d{2}(?:-\d{2})?",date): return None
    if date[:7]<"1859-09" or date[:7]>"1899-06": return None
    # Proxy ages based on the known birth year. No invented childhood.
    year=int(date[:4])
    return ("formative",2) if year<1868 else ("adult",4)

class Style:
    def __init__(self,d):
        self.d=d
        self.db=d.db
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS style_exposures(source_turn INTEGER PRIMARY KEY REFERENCES turns(id),
            marker TEXT NOT NULL, act TEXT NOT NULL, speaker TEXT NOT NULL,
            event_id TEXT NOT NULL, body TEXT NOT NULL, date TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS style_habits(marker TEXT NOT NULL, act TEXT NOT NULL,
            adopted_turn INTEGER NOT NULL REFERENCES turns(id), phase TEXT NOT NULL,
            hits INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(marker,act));
        CREATE TABLE IF NOT EXISTS style_uses(turn_id INTEGER PRIMARY KEY REFERENCES turns(id),
            marker TEXT NOT NULL, act TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS style_state(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        """)
    def split(self,text):
        m=PREFIX.fullmatch(text)
        if m and question_act(m[2]):
            return m[1].casefold(),m[2]
        return None,text
    def sealed(self):
        return self.db.execute("SELECT 1 FROM style_state WHERE key='sealed'").fetchone() is not None
    def seal(self):
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO style_state VALUES('sealed','true')")
    def status(self):
        return {"sealed":self.sealed(),"habits":[dict(r) for r in self.db.execute("SELECT * FROM style_habits ORDER BY adopted_turn")]}
    def historical_phase(self,event,origin):
        if origin!="simulated_dialogue" or not event or self.sealed(): return None
        row=self.db.execute("SELECT date FROM replay WHERE event_id=? AND completed=0",(event,)).fetchone()
        if not row: return None
        p=phase(row[0])
        return (row[0],*p) if p else None
    def observe(self,turn,marker,core,speaker,event,origin):
        if not self.d.learn or not marker: return
        info=self.historical_phase(event,origin)
        act=question_act(core)
        if not info or not act: return
        date,stage,threshold=info
        self.db.execute("INSERT OR IGNORE INTO style_exposures VALUES(?,?,?,?,?,?,?)",
                        (turn,marker,act,speaker,event,core.casefold(),date))
        n=self.db.execute("SELECT count(DISTINCT event_id),count(DISTINCT body) FROM style_exposures WHERE marker=? AND act=?",
                          (marker,act)).fetchone()
        # Repetition within one encounter does not induce a habit. Different
        # scenes AND different question bodies must support the same opening.
        if n[0]>=threshold and n[1]>=threshold:
            count=self.db.execute("SELECT count(*) FROM style_habits").fetchone()[0]
            if count<8:
                self.db.execute("INSERT OR IGNORE INTO style_habits(marker,act,adopted_turn,phase) VALUES(?,?,?,?)",
                                (marker,act,turn,stage))
    def render(self,turn,rule,marker,reply,speaker):
        act=question_act(reply)
        if not act or rule=="fallback" or PREFIX.fullmatch(reply): return reply
        last=self.db.execute("SELECT max(turn_id) FROM style_uses").fetchone()[0]
        # Sparse use and no immediate parroting. Never change propositions.
        if last is not None and turn-last<4: return reply
        habits=list(self.db.execute("SELECT * FROM style_habits WHERE act=? AND adopted_turn<? ORDER BY hits,adopted_turn",(act,turn)))
        for h in habits:
            if h["marker"]==marker: continue
            form=SURFACE[h["marker"]]
            # Only the interrogative's initial letter is adjusted.
            result=form+", "+reply[0].lower()+reply[1:]
            self.db.execute("INSERT INTO style_uses VALUES(?,?,?)",(turn,h["marker"],act))
            self.db.execute("UPDATE style_habits SET hits=hits+1 WHERE marker=? AND act=?",(h["marker"],act))
            return result
        return reply
    def finish(self,turn,rule,original,core,marker,reply,speaker,event,origin):
        # Render first: the current utterance cannot immediately induce its own
        # imitation. Keep the original input and actual emitted reply together.
        reply=self.render(turn,rule,marker,reply,speaker)
        self.observe(turn,marker,core,speaker,event,origin)
        self.db.execute("UPDATE turns SET utterance=?,reply=? WHERE id=?",(original,reply,turn))
        return reply
