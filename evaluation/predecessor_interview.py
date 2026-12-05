"""Independent exploratory interview: original-data PARRY port vs current Python Pretorius.

The two personas differ; this measures how each handles ordinary conversational
moves, not fidelity to the other character. No automatic quality ranking.
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from pretorius import Doctor

INTERVIEWS=[
    ["Hello.","What do you do for a living?","Do you enjoy it?","Why?","What interests you?","Tell me more.","That is interesting.","Let's talk about something else."],
    ["Would you like some tea?","I brought a book.","Do you like reading?","I prefer a walk in the evening.","What about you?","I disagree.","I am sorry.","Good night."],
    ["I had a rather difficult day.","I lost something important.","Have you ever lost anything?","What happened?","I do not understand.","Never mind.","What would you like to discuss?","Goodbye."]
]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parry",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--db",type=Path)
    a=p.parse_args()
    path=a.parry.resolve()
    spec=importlib.util.spec_from_file_location("historical_parry",path/"parry.py")
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    result=[]
    for i,questions in enumerate(INTERVIEWS):
        old=m.Parry(suppress=True,anger="MILD",fear="LOW",mistrust="HIGH",echo=False,rdata=str(path/"RDATA"))
        current=Doctor(":memory:",seed=2015,learn=False)
        if a.db:
            import sqlite3
            source=sqlite3.connect(a.db.resolve().as_uri()+"?mode=ro",uri=True)
            try: source.backup(current.db)
            finally: source.close()
        try:
            for q in questions:
                old.out.clear()
                ended=old.ende
                if not ended: old.hear(q)
                row={"interview":i,"input":q,"parry":None if ended else " / ".join(old.out),"parry_ended":bool(old.ende),"pretorius":current.respond(q,speaker="Visitor",origin="evaluation")}
                result.append(row)
                print(json.dumps(row,ensure_ascii=False),flush=True)
        finally: current.close()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps({"conditions":{"parry":"1972 source-data Python port; strong, mild anger, low fear, high mistrust; nonverbal display suppressed","pretorius":"Python runtime, learning disabled; "+("35-event checkpoint" if a.db else "untrained")},"interviews":result},indent=2),encoding="utf-8")
if __name__=="__main__": main()
