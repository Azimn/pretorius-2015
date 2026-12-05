"""Selective plasticity: tentative reported knowledge, stable personal dispositions.

These are provisional authored character priors and a small evidence-processing
mechanism. They are not inferred moral psychology or a DCC score. Distinct
speakers are a corroboration proxy, not proof of independent evidence.
"""
import re

# Different axes have different change costs. The two stance domains are
# intentionally narrow, to avoid interpreting arbitrary speech as persuasion.
DOMAINS={
    "record keeping":{
        "initial":"undecided","threshold":2,
        "options":("record every result","record only successes"),
        "query":r"(?:should we record (?:every result|only successes)|how should we keep our experimental records|what is your view on recording failures)",
        "proposals":r"(?:we should|you should|i recommend that we) (record every result|record only successes)",
        "responses":{
            "undecided":"I have not settled the question. Which practice makes the next experiment more useful?",
            "record every result":"Record the failures as well. A ledger is not a monument to its author's vanity.",
            "record only successes":"For the present I favor recording successes, though I would want the failed trials kept somewhere.",
        },
    },
    "career":{
        "initial":"independent research","threshold":6,
        "options":("independent research","a clerical career"),
        "query":r"(?:what career do you want|would you prefer independent research or a clerical career|what do you intend to do with your life)",
        "proposals":r"(?:you should choose|you ought to choose|i recommend) (independent research|a clerical career)",
        "responses":{
            "independent research":"I intend to investigate the nature of life. A respectable desk is not a satisfactory substitute.",
            "a clerical career":"I am prepared to consider a clerical career, although it is hardly the ambition with which I began.",
        },
    },
}
def norm(text): return " ".join(text.strip().split()).strip(" .?!").casefold()

class Temperament:
    def __init__(self,d):
        self.d=d
        self.db=d.db
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS revision_reports(source_turn INTEGER PRIMARY KEY REFERENCES turns(id),
          subject TEXT NOT NULL, candidate TEXT NOT NULL, prior_turn INTEGER NOT NULL,
          speaker TEXT NOT NULL, event_id TEXT, supports INTEGER NOT NULL);
        CREATE INDEX IF NOT EXISTS revision_support ON revision_reports(subject,prior_turn,candidate,speaker);
        CREATE TABLE IF NOT EXISTS revision_events(source_turn INTEGER PRIMARY KEY REFERENCES turns(id),
          subject TEXT NOT NULL, previous_value TEXT NOT NULL, new_value TEXT NOT NULL, prior_turn INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS stances(domain TEXT PRIMARY KEY, value TEXT NOT NULL, version INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS stance_evidence(source_turn INTEGER PRIMARY KEY REFERENCES turns(id),
          domain TEXT NOT NULL, option TEXT NOT NULL, speaker TEXT NOT NULL, outcome TEXT NOT NULL, version INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS stance_changes(source_turn INTEGER PRIMARY KEY REFERENCES turns(id),
          domain TEXT NOT NULL, previous_value TEXT NOT NULL, new_value TEXT NOT NULL, version INTEGER NOT NULL);
        """)
        with self.db:
            for domain,profile in DOMAINS.items():
                self.db.execute("INSERT OR IGNORE INTO stances(domain,value) VALUES(?,?)",(domain,profile["initial"]))
    def status(self):
        return {"stances":[{**dict(r),"revision_threshold":DOMAINS[r["domain"]]["threshold"]} for r in self.db.execute("SELECT * FROM stances ORDER BY domain")],
                "factual_revisions":self.db.execute("SELECT count(*) FROM revision_events").fetchone()[0]}
    def challenge(self,prior,value,speaker):
        """A repeated assertion by one source cannot rewrite reported knowledge."""
        supporters={r[0].casefold() for r in self.db.execute(
            "SELECT speaker FROM revision_reports WHERE subject=? AND prior_turn=? AND lower(candidate)=? AND supports=1",
            (prior["subject"],prior["source_turn"],value.casefold()))}
        # Require two different corroborating speakers, excluding the original
        # source. This measures convergence of reports, not objective truth.
        eligible=speaker.casefold()!=prior["speaker"].casefold()
        supporters.add(speaker.casefold()) if eligible else None
        revise=self.d.learn and len(supporters)>=2
        label=prior["label"]
        if revise:
            reply=f"Two accounts now contradict my earlier information about {label}. I shall provisionally revise it to {value}."
            rid="revision:corroborated"
        else:
            reply=f"I previously understood {label} to be {prior['value']}. What accounts for the difference?"
            rid="contradiction"
        return reply,rid,{"subject":prior["subject"],"candidate":value,"prior_turn":prior["source_turn"],"previous":prior["value"],"eligible":eligible,"revise":revise}
    def record_challenge(self,r,speaker,event,turn):
        self.db.execute("INSERT INTO revision_reports VALUES(?,?,?,?,?,?,?)",
            (turn,r["subject"],r["candidate"],r["prior_turn"],speaker,event,int(r["eligible"])))
        if r["revise"]:
            self.db.execute("INSERT INTO revision_events VALUES(?,?,?,?,?)",
                (turn,r["subject"],r["previous"],r["candidate"],r["prior_turn"]))
            self.db.execute("UPDATE facts SET value=?,speaker=?,event_id=?,source_turn=?,revisions=revisions+1 WHERE subject=? AND source_turn=?",
                (r["candidate"],speaker,event,turn,r["subject"],r["prior_turn"]))
            self.db.execute("UPDATE rules SET source_turn=? WHERE subject=?",(turn,r["subject"]))
        return True
    def handle(self,text,speaker,event,origin):
        q=norm(text)
        with self.db:
            for domain,p in DOMAINS.items():
                row=self.db.execute("SELECT * FROM stances WHERE domain=?",(domain,)).fetchone()
                current=row["value"]
                if re.fullmatch(p["query"],q):
                    reply=p["responses"][current]
                    self.d.language.record(text,speaker,event,origin,reply,"temperament:stance")
                    return reply
                proposal=re.fullmatch(p["proposals"],q)
                if proposal:
                    if proposal[1]==current:
                        reply="On that point we are in agreement."
                    elif domain=="career" and current=="independent research":
                        reply="I appreciate the advice. I do not, however, intend to surrender my investigations merely because another occupation is more respectable."
                    else:
                        reply="A proposal is not a result. What has the practice actually accomplished?"
                    self.d.language.record(text,speaker,event,origin,reply,"temperament:proposal")
                    return reply
            # Bounded natural report of an outcome. A recommendation alone has
            # no vote. Different speakers + different outcome text required.
            match=re.fullmatch(r"i tried (recording every result|recording only successes|independent research|a clerical career)(?:,? and|\.)(?: it)? (?:helped|worked|succeeded)(?: by)? (.+)",q)
            if not match or len(match[2])>160 or re.search(r"\b(?:not|never|perhaps|maybe|might|could|if)\b",match[2]):
                return None
            option={"recording every result":"record every result","recording only successes":"record only successes"}.get(match[1],match[1])
            domain=next(k for k,p in DOMAINS.items() if option in p["options"])
            p=DOMAINS[domain]
            row=self.db.execute("SELECT * FROM stances WHERE domain=?",(domain,)).fetchone()
            supporters={r["speaker"].casefold() for r in self.db.execute("SELECT speaker FROM stance_evidence WHERE domain=? AND option=? AND version=?",(domain,option,row["version"]))}
            outcomes={r["outcome"] for r in self.db.execute("SELECT outcome FROM stance_evidence WHERE domain=? AND option=? AND version=?",(domain,option,row["version"]))}
            change=self.d.learn and option!=row["value"] and len(supporters|{speaker.casefold()})>=p["threshold"] and len(outcomes|{match[2]})>=p["threshold"]
            if change:
                reply="Very well. I shall reconsider the practice in light of those accounts. "+p["responses"][option]
            elif domain=="career":
                reply="That may be an excellent arrangement for you. I have not yet found it sufficient reason to alter my own plans."
            else:
                reply="That is a useful report. I should like to see whether the same result can be obtained elsewhere."
            turn=self.d.language.record(text,speaker,event,origin,reply,"temperament:revision" if change else "temperament:evidence")
            if self.d.learn:
                self.db.execute("INSERT INTO stance_evidence VALUES(?,?,?,?,?,?)",(turn,domain,option,speaker,match[2],row["version"]))
                self.db.execute("UPDATE turns SET learned=1 WHERE id=?",(turn,))
                if change:
                    self.db.execute("INSERT INTO stance_changes VALUES(?,?,?,?,?)",(turn,domain,row["value"],option,row["version"]))
                    self.db.execute("UPDATE stances SET value=?,version=version+1 WHERE domain=?",(option,domain))
            return reply
