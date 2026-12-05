"""Chronological historical exposure. The teacher speaks; only Doctor responds."""
import argparse
import json
import urllib.request
from pathlib import Path
from pretorius import Doctor
from development_policy import check_event, check_teacher_line, POLICY_PROMPT, DevelopmentBoundaryError

ARCHIVE = Path(__file__).parent / "canon" / "Pretorius_v12_450_Events_Complete.jsonl"

def load_events(path=ARCHIVE):
    with open(path,encoding="utf-8") as f:
        events=[json.loads(line) for line in f if line.strip()]
    for event in events: check_event(event)
    ids=[e["event_id"] for e in events]
    orders=[e["chronological_order"] for e in events]
    if len(ids)!=len(set(ids)) or orders!=sorted(set(orders)):
        raise ValueError("Archive has duplicate IDs or invalid chronology")
    return events

def scripted(event, history):
    # A smoke-test exposure, not simulated historical dialogue.
    if history: return None
    speaker=next((x for x in event["participants"] if x!="Septimus Pretorius"),"Historical narrator")
    # The actual observation is provided as reported context, not injected as a memory.
    return speaker, "Consider this: "+event["observations"].rstrip(".")+"."

class OllamaTeacher:
    def __init__(self,model,url="http://127.0.0.1:11434/api/chat"):
        self.model=model
        self.url=url
    def __call__(self,event,history):
        # No target belief changes, future outcomes or first-person memory supplied.
        scene={k:event[k] for k in ("event_id","approximate_date","title","participants","locations","observations")}
        system=("Roleplay a historically plausible person other than Septimus Pretorius in the supplied scene. "
                "Provide ONE short spoken utterance, respond naturally to the actual doctor reply, and explain unfamiliar terms plainly if asked. "
                "Do not write the doctor's words, set his beliefs, use modern knowledge, or claim the scene is a real historical record. "
                "Return JSON only: {\"speaker\":\"name from participants other than Septimus Pretorius\",\"text\":\"utterance\"}. "
                "If the encounter has naturally ended return {\"end\":true}.")
        system+=" "+POLICY_PROMPT
        messages=[{"role":"system","content":system},{"role":"user","content":json.dumps({"scene":scene,"conversation":history},ensure_ascii=False)}]
        req=urllib.request.Request(self.url,data=json.dumps({"model":self.model,"messages":messages,"stream":False,"format":"json"}).encode(),
                                   headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req,timeout=120) as response:
            answer=json.loads(response.read())["message"]["content"]
        x=json.loads(answer)
        if x.get("pause") is True: raise DevelopmentBoundaryError("Teacher requested ethical review.")
        if x.get("end") is True: return None
        allowed=set(event["participants"])-{"Septimus Pretorius"}
        if x.get("speaker") not in allowed or not isinstance(x.get("text"),str) or not x["text"].strip() or len(x["text"])>2000:
            raise ValueError("Teacher returned an invalid participant or utterance")
        return x["speaker"],x["text"]

def run_event(doctor,event,teacher,max_turns=12,origin="simulated_dialogue"):
    check_event(event)
    eid=event["event_id"]
    r=doctor.db.execute("SELECT completed FROM replay WHERE event_id=?",(eid,)).fetchone()
    if r and r[0]: return []
    with doctor.db:
        doctor.db.execute("INSERT OR IGNORE INTO replay VALUES(?,?,0)",(eid,event["approximate_date"]))
    history=[dict(r) for r in doctor.db.execute("SELECT speaker,utterance,reply FROM turns WHERE event_id=? ORDER BY id",(eid,))]
    for _ in range(len(history),max_turns):
        line=teacher(event,history)
        if line is None: break
        speaker,utterance=line
        if origin in {"simulated_dialogue","simulated_observation"}: check_teacher_line(utterance)
        reply=doctor.respond(utterance,speaker,eid,origin)
        history.append({"speaker":speaker,"utterance":utterance,"reply":reply})
    with doctor.db:
        doctor.db.execute("UPDATE replay SET completed=1 WHERE event_id=?",(eid,))
    return history

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="development.sqlite3")
    p.add_argument("--archive",type=Path,default=ARCHIVE)
    p.add_argument("--limit",type=int,default=5,help="Maximum newly completed events")
    p.add_argument("--turns",type=int,default=12)
    p.add_argument("--model",help="Optional local Ollama teacher. Without this, use source observation smoke test.")
    p.add_argument("--url",default="http://127.0.0.1:11434/api/chat")
    p.add_argument("--frozen",action="store_true")
    a=p.parse_args()
    if a.limit<1 or a.turns<1: p.error("limit and turns must be positive")
    d=Doctor(a.db,learn=not a.frozen)
    teacher=OllamaTeacher(a.model,a.url) if a.model else scripted
    done=0
    try:
        for event in load_events(a.archive):
            row=d.db.execute("SELECT completed FROM replay WHERE event_id=?",(event["event_id"],)).fetchone()
            if row and row[0]: continue
            h=run_event(d,event,teacher,a.turns,"simulated_dialogue" if a.model else "historical_observation_smoke")
            print(json.dumps({"event":event["event_id"],"dialogue":h,"counts":d.counts()},ensure_ascii=False),flush=True)
            done+=1
            if done>=a.limit: break
    finally: d.close()
if __name__=="__main__": main()
