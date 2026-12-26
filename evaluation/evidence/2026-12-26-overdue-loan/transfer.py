"""Post-build author-aware response-contingent transfer, not blind evaluation."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_overdue_loan import OverdueLoanVisit
from pach_preference_phrasing import PreferencePhrasingVisit
profiles=[
 ("engraver","My colleague lent me an atlas, and I have kept it longer than I meant to.","atlas"),
 ("retired_clerk","I borrowed an umbrella from my sister and have kept it rather too long.","umbrella"),
 ("quiet_visitor","My friend lent me a dictionary and I have kept it longer than I intended.","dictionary")]
for label,cls in [("before",PreferencePhrasingVisit),("after",OverdueLoanVisit)]:
 with (Path(sys.argv[1])/f'transfer-{label}.jsonl').open('x') as f:
  for name,opening,item in profiles:
   v=cls(Individual(),name);reply=None
   for i in range(6):
    if i==0:q="Good evening."
    elif i==1:q=opening
    elif i==2:q=f"I have the {item} at home, quite unharmed."
    elif i==3:q="I will return it tomorrow. I would rather not make a lengthy apology." if "when" in reply.lower() else "An apology ought to be sufficient. Do you think otherwise?"
    elif i==4:q="I shall return it tomorrow."
    else:q="Good night."
    reply,t=v.turn(q)
    f.write(json.dumps({'visitor':name,'turn':i+1,'input':q,'reply':reply,'route':t['route'],'calls':t['calls']})+'\n')
