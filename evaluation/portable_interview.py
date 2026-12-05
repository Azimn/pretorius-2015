"""Run actual upstream RiveScript and collect raw multi-turn transcripts."""
import argparse,json,sys,random
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from pretorius import Doctor
from evaluation.authored_interview import CASES

EXTRA=[
["Good evening.","Are you religious?","Why?","Only God should create life.","Is that blasphemy?","Let's talk about something else.","May I pour you a little wine?","Good night."],
["Do you read poetry?","Can you recite a poem?","That's beautiful.","Are you scared of dying?","I see.","Goodbye."],
["Tell me about your habits.","Go on.","Why?","Go on.","Why don't you replace it?","Never mind.","What would you like to drink?"],
["Do you have a wife?","Why aren't you married?","Do you believe in love?","Have you ever been in love?","You're rather vain.","What are your vices?","What about gin?"],
["You make life?","Friend?","Me hungry.","No understand.","Me go."],
["Tell me about Henry.","Go on.","Is that better?","Go on.","Have you seen Henry?","What are you working on?","Goodbye."],
["I had a rather difficult day.","I lost something important.","No.","Thank you.","Would you like to take a walk?","What subjects interest you?","Why?"]
    ,["Have you a wife?","Why not?","You seem very vain.","What can I pour you?","I thought cigars were your weakness.","Goodbye."],
    ["What keeps you occupied?","Why?","What do you do when you are not working?","What kind of music?","Tell me something amusing.","What happened?"],
    ["Tell me about Henry.","And then.","Which is better?","Continue.","Do you believe the devil exists?","Men should not create life."],
    ["Tell me about your teacup.","Tell me more.","Go on.","Why not buy a new one?","Would you care for a cup of tea?"]
,
    ["Why were you dismissed?","Why?","Go on.","What about Henry?","Go on.","Would you go back?"],
    ["Were you ever poor?","How did you survive?","Who helped you when you were poor?","Did you ever go hungry?","Were you ever too poor to buy gin?","Could you always afford cigars?","What would you like to drink?"],
    ["Tell me about Kappel.","Go on.","Why did you try it?","Go on.","Do you miss him?","I'm sorry for your loss."],
    ["Have you ever failed?","Give me an example.","Did you give up?","Go on.","What did you do?","What do you do when you fail?","Do you curse God?"],
    ["What is your only weakness?","I thought cigars were your weakness.","Do you enjoy cigars?","I thought gin was your weakness.","Do you drink to forget?","Shall I get you a cigar?"],
    ["Are you bitter?","Do you want revenge?","Do you blame everyone else?","Did suffering make you cruel?","Do you have regrets?","Let's talk about something else.","Would you care for a cup of tea?"]
]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--engine",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--db",type=Path)
    a=p.parse_args()
    sys.path.insert(0,str(a.engine.resolve()))
    from rivescript import RiveScript
    bot=RiveScript(utf8=False,strict=True)
    bot.load_file(str(ROOT/"authored"/"portable"/"pretorius.rive"))
    bot.sort_replies()
    random.seed(2015)
    rows=[]
    for i,case in enumerate(CASES+EXTRA):
        d=Doctor(":memory:",seed=2015,learn=False)
        try:
            if a.db:
                import sqlite3
                with sqlite3.connect(a.db.resolve().as_uri()+"?mode=ro",uri=True) as src:
                    src.backup(d.db)
            for j,q in enumerate(case):
                reply=bot.reply("visitor"+str(i),q)
                row={"case":i,"turn":j,"input":q,"portable":reply,"python_reference":d.respond(q,speaker="Visitor",origin="evaluation")}
                rows.append(row);print(json.dumps(row,ensure_ascii=False),flush=True)
        finally:d.close()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(rows,indent=2),encoding="utf-8")
    assert len(rows)==sum(map(len,CASES+EXTRA))
    assert all(x["portable"] and not x["portable"].startswith("ERR:") for x in rows)
    assert any("Damn God" in x["portable"] for x in rows)
    assert any("stars remain" in x["portable"] for x in rows)
    # Regression checks for opposite-polarity questions about scarcity.
    poverty={x["input"]:x["portable"] for x in rows if x["case"]==18}
    assert poverty["Were you ever too poor to buy gin?"].startswith("Yes.")
    assert poverty["Could you always afford cigars?"].startswith("Certainly not.")
    # This only proves that authored material runs, not that it is convincing.
if __name__=="__main__":main()
