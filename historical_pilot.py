"""Twenty authored source-aligned encounters; the character supplies every reply.

This is a deliberately authored curriculum, not spontaneous dialogue. It is
separate from the archive-control and adaptive LLM-driven lifetime runs.
"""
import argparse
import json
from pathlib import Path
from pretorius import Doctor
from replay import load_events,run_event
from lifetime import export,checkpoint

PILOT=Path(__file__).parent/"canon"/"pilot_dialogue.json"

def run(output,frozen=False,limit=20,style_curriculum=False,extended=False):
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    d=Doctor(output/"life.sqlite3",seed=2015,learn=not frozen)
    source=PILOT.with_name("pilot_extended_dialogue.json") if extended else (PILOT.with_name("pilot_style_dialogue.json") if style_curriculum else PILOT)
    scenes=json.loads(source.read_text(encoding="utf-8"))[:limit]
    events=load_events()[:len(scenes)]
    profile={"teacher":"authored-extended-v1" if extended else ("authored-pilot-style-v1" if style_curriculum else "authored-pilot-v2"),"learning":not frozen,"seed":2015,"limit":limit}
    try:
        if [s["event_id"] for s in scenes]!=[e["event_id"] for e in events]:
            raise ValueError("Pilot does not match the archive prefix")
        with d.db:
            d.db.execute("CREATE TABLE IF NOT EXISTS lifetime_profile(id INTEGER PRIMARY KEY CHECK(id=1), value TEXT NOT NULL)")
            row=d.db.execute("SELECT value FROM lifetime_profile WHERE id=1").fetchone()
            encoded=json.dumps(profile,sort_keys=True)
            if row and row[0]!=encoded: raise ValueError("Different training profile")
            if not row and d.counts()["turns"]: raise ValueError("Existing state has no matching profile")
            d.db.execute("INSERT OR IGNORE INTO lifetime_profile VALUES(1,?)",(encoded,))
        for idx,(event,scene) in enumerate(zip(events,scenes),1):
            turns=scene["turns"]
            if any(p not in event["participants"] or p=="Septimus Pretorius" for p,_ in turns):
                raise ValueError("Invalid pilot participant")
            def teacher(event,history):
                return turns[len(history)] if len(history)<len(turns) else None
            run_event(d,event,teacher,len(turns),"simulated_dialogue")
            checkpoint(d,output,event,idx,profile)
        for row in d.db.execute("SELECT event_id,speaker,utterance,reply,rule_id FROM turns ORDER BY id"):
            print(json.dumps(dict(row),ensure_ascii=False))
        report=export(d,output,profile)
        print(json.dumps(report))
        return report
    finally: d.close()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",default="historical-pilot")
    p.add_argument("--frozen",action="store_true")
    p.add_argument("--limit",type=int,default=20,choices=range(1,36))
    p.add_argument("--style-curriculum",action="store_true",help="Use the alternate period-register curriculum.")
    p.add_argument("--extended",action="store_true",help="Use the 35-event curriculum.")
    a=p.parse_args()
    if a.limit>20 and not a.extended: p.error("More than 20 events requires --extended.")
    run(a.output,a.frozen,a.limit,a.style_curriculum,a.extended)
if __name__=="__main__": main()
