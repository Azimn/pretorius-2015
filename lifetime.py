"""Run the reconstructed 1859-1899 life through the independent conversational runtime."""
import argparse
import hashlib
import json
import random
import re
import sqlite3
import time
from pathlib import Path
from pretorius import Doctor, SEED
from development_policy import POLICY_PROMPT, check_teacher_line, DevelopmentBoundaryError
from replay import ARCHIVE, load_events, OllamaTeacher, run_event

def cues(event):
    # Malformed headings embedded in the original source are not spoken.
    good=[]
    for c in event["recall_cues"]:
        if isinstance(c,str) and 1<=len(c)<=90 and "\n" not in c and not re.search(r"[,:?!]",c):
            if c.casefold() not in {x.casefold() for x in good}: good.append(c)
    return good or [event["event_id"]]

class ArchiveTeacher:
    """Deterministic, source-grounded control. Not natural or LLM-generated dialogue."""
    def __init__(self,events):
        self.index={e["event_id"]:e for e in events}
    def __call__(self,event,history):
        people=[p for p in event["participants"] if p!="Septimus Pretorius"] or ["Scene narrator"]
        n=len(history)
        cue=cues(event)[0]
        observation=event["observations"].strip()
        # Source-derived utterances, framed as reports rather than new canonical facts.
        if n==0: return people[0],f"About {cue}: {observation}"
        if n==1: return people[-1],f"Do you remember {cue}?"
        if n==2:
            linked=[self.index[x] for x in event.get("links_to_prior_events",[]) if x in self.index and self.index[x]["chronological_order"]<event["chronological_order"]]
            if linked:
                return people[0],f"What do you recall about {cues(linked[-1])[0]}?"
            return people[0],"What do you think?"
        if n==3: return people[-1],"I see. Thank you."
        if n==4: return people[0],f"Tell me about {cue}."
        if n==5: return people[-1],"Goodbye."
        return None

class AdaptiveTeacher:
    """A local LLM portrays other people. It cannot write rules or Doctor replies."""
    def __init__(self,model,url,minimum,maximum,events,doctor):
        self.base=OllamaTeacher(model,url)
        self.minimum=minimum
        self.maximum=maximum
        self.events={e["event_id"]:e for e in events}
        self.doctor=doctor
    def __call__(self,event,history):
        import urllib.request
        people=[p for p in event["participants"] if p!="Septimus Pretorius"] or ["Scene narrator"]
        allowed={e for e in event.get("links_to_prior_events",[]) if e in self.events and self.events[e]["chronological_order"]<event["chronological_order"]}
        prior=[]
        for eid in sorted(allowed):
            rows=self.doctor.db.execute("SELECT speaker,utterance,reply FROM turns WHERE event_id=? ORDER BY id DESC LIMIT 4",(eid,)).fetchall()
            prior.extend(dict(r) for r in reversed(rows))
        scene={k:event[k] for k in ("event_id","approximate_date","title","locations","observations")}
        scene["participants"]=people
        scene["recall_cues"]=cues(event)
        scene["prior_actual_dialogue"]=prior[-12:]
        system=("You are directing a fictional historical encounter in the nineteenth century. "
                "Speak as ONE participant other than Septimus Pretorius; never impersonate him. "
                "Use the actual previous reply to carry the conversation forward. Keep speech short, period-appropriate, and grounded in scene observations. "
                "Avoid reciting retrospective psychology or inventing consequential history. "
                "If he asks what a word means, explain it plainly in a sentence such as 'A millstream is a channel carrying water to a mill.' "
                "Sometimes naturally mention a concrete topic with 'As for [topic], [observation].' "
                "If he misunderstands you, clarify rather than writing a response for him. "
                "Do not repeat the same utterance or force agreement. The doctor learns only from the text you speak. "
                "Give each participant a distinct, period-appropriate voice and recurring natural expressions. Reuse a character’s established phrasing across encounters where available. Avoid modern slang, caricature, and deliberate imitation drills. "
                "If no other person is present, the Scene narrator may report a perceptible event, but must not claim a human conversation. "
                "Return JSON with speaker and text, or end:true only after the minimum exchange count.")
        system+=" "+POLICY_PROMPT
        prompt={"scene":scene,"actual_dialogue":history,"minimum_remaining":max(0,self.minimum-len(history)),"maximum_remaining":self.maximum-len(history)}
        messages=[{"role":"system","content":system},{"role":"user","content":json.dumps(prompt,ensure_ascii=False)}]
        for attempt in range(3):
            body={"model":self.base.model,"messages":messages,"stream":False,"format":"json","options":{"temperature":0.65}}
            req=urllib.request.Request(self.base.url,data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
            try:
                with urllib.request.urlopen(req,timeout=180) as r: x=json.loads(json.loads(r.read())["message"]["content"])
                if x.get("pause") is True: raise DevelopmentBoundaryError("Teacher requested ethical review.")
                if x.get("end") is True and len(history)>=self.minimum: return None
                if x.get("speaker") in people and isinstance(x.get("text"),str) and 0<len(x["text"].strip())<=2000:
                    if x["text"].strip().casefold() not in {h["utterance"].strip().casefold() for h in history}:
                        return x["speaker"],check_teacher_line(x["text"])
                raise ValueError("Invalid or repeated teacher turn")
            except DevelopmentBoundaryError:
                raise
            except (ValueError,KeyError,TypeError) as e:
                messages.append({"role":"user","content":"Return a valid new speaker/text JSON object. Do not end before the minimum."})
                if attempt==2: raise
        raise RuntimeError("Teacher failed")

def checkpoint(d,output,event,index,profile):
    name=f"checkpoint-{index:03d}"
    path=output/(name+".sqlite3")
    tmp=output/(name+".tmp.sqlite3")
    target=sqlite3.connect(tmp)
    try: d.db.backup(target)
    finally: target.close()
    tmp.replace(path)
    summary={"event":event["event_id"],"date":event["approximate_date"],"index":index,"profile":profile,"counts":d.counts()}
    (output/(name+".json")).write_text(json.dumps(summary,indent=2),encoding="utf-8")
    return summary

def export(d,output,profile):
    with (output/"dialogue.jsonl").open("w",encoding="utf-8") as f:
        for r in d.db.execute("SELECT * FROM turns ORDER BY id"):
            f.write(json.dumps(dict(r),ensure_ascii=False)+"\n")
    with (output/"learned-rules.jsonl").open("w",encoding="utf-8") as f:
        for table in ("rules","experience_rules","lexical_aliases","constructions","construction_examples","partner_preferences","discourse_reports","discourse_patterns","style_exposures","style_habits","style_uses","revision_reports","revision_events","stances","stance_evidence","stance_changes"):
            for r in d.db.execute("SELECT * FROM "+table):
                f.write(json.dumps({"type":table,**dict(r)},ensure_ascii=False)+"\n")
    counts=d.counts()
    completed=d.db.execute("SELECT count(*) FROM replay WHERE completed=1").fetchone()[0]
    hits=d.db.execute("SELECT coalesce(sum(hits),0) FROM experience_rules").fetchone()[0]
    distribution={r[0]:r[1] for r in d.db.execute("SELECT CASE WHEN rule_id LIKE 'experience:%' THEN 'experience-recall' WHEN rule_id LIKE 'learned:%' THEN 'learned-fact' WHEN rule_id LIKE 'seed:%' THEN 'seed' ELSE rule_id END,count(*) FROM turns GROUP BY 1")}
    report={"temperament":d.temperament.status(),"style":d.style.status(),"profile":profile,"completed_events":completed,"counts":counts,"experience_rule_hits":hits,"reply_types":distribution,
            "seed_rule_families":len(SEED),"limitations":"Archive mode is scripted exposure, not natural dialogue. Learning includes bounded capability constructions, aliases, partner preferences, definitions, cue-linked reports, action frames and speech acts; not unrestricted grammar induction."}
    (output/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    return report

def run(args):
    events=load_events(args.archive)
    output=Path(args.output)
    output.mkdir(parents=True,exist_ok=True)
    profile={"archive_sha256":hashlib.sha256(Path(args.archive).read_bytes()).hexdigest(),"teacher":"ollama" if args.model else "archive-control","model":args.model,
             "learning":not args.frozen,"minimum":args.minimum,"maximum":args.turns,"seed":args.seed}
    d=Doctor(output/"life.sqlite3",seed=args.seed,learn=not args.frozen)
    try:
        with d.db:
            d.db.execute("CREATE TABLE IF NOT EXISTS lifetime_profile(id INTEGER PRIMARY KEY CHECK(id=1), value TEXT NOT NULL)")
            row=d.db.execute("SELECT value FROM lifetime_profile WHERE id=1").fetchone()
            encoded=json.dumps(profile,sort_keys=True)
            if row and row[0]!=encoded: raise ValueError("Training profile differs; use a new output directory.")
            if not row and d.counts()["turns"]: raise ValueError("Existing database has no matching training profile.")
            d.db.execute("INSERT OR IGNORE INTO lifetime_profile VALUES(1,?)",(encoded,))
        teacher=AdaptiveTeacher(args.model,args.url,args.minimum,args.turns,events,d) if args.model else ArchiveTeacher(events)
        done=0
        for idx,event in enumerate(events,1):
            row=d.db.execute("SELECT completed FROM replay WHERE event_id=?",(event["event_id"],)).fetchone()
            if row and row[0]: continue
            # Do not mix the two solo scenes with simulated interpersonal conversation.
            solo=not any(p!="Septimus Pretorius" for p in event["participants"])
            origin=("simulated_observation" if solo else "simulated_dialogue") if args.model else "archive_dialogue_control"
            history=run_event(d,event,teacher,args.turns,origin)
            done+=1
            print(json.dumps({"index":idx,"event":event["event_id"],"turns":len(history),"counts":d.counts()},ensure_ascii=False),flush=True)
            if idx%args.checkpoint==0 or idx==len(events):
                print(json.dumps(checkpoint(d,output,event,idx,profile)),flush=True)
            if done>=args.limit: break
    finally:
        if args.model and d.db.execute("SELECT count(*) FROM replay WHERE completed=1").fetchone()[0]==len(events) and events[-1]["approximate_date"][:7]=="1899-06":
            d.style.seal()
        print(json.dumps(export(d,output,profile),indent=2),flush=True)
        d.close()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",type=Path,default=ARCHIVE)
    p.add_argument("--output",default="development")
    p.add_argument("--model",help="Local Ollama model. Omit for the deterministic archive control.")
    p.add_argument("--url",default="http://127.0.0.1:11434/api/chat")
    p.add_argument("--limit",type=int,default=450,help="Newly completed events per invocation")
    p.add_argument("--turns",type=int,default=24)
    p.add_argument("--minimum",type=int,default=8)
    p.add_argument("--checkpoint",type=int,default=25)
    p.add_argument("--seed",type=int,default=2015)
    p.add_argument("--frozen",action="store_true")
    a=p.parse_args()
    if min(a.limit,a.turns,a.minimum,a.checkpoint)<1 or a.minimum>a.turns: p.error("Invalid training bounds")
    run(a)

if __name__=="__main__": main()
