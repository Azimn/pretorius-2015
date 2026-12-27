import collections,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_answer_uncertainty import AnswerUncertaintyVisit
arm=sys.argv[2]
if arm=="candidate":
 from pach_mixed_motives import MixedMotivesVisit
 cls=MixedMotivesVisit
else: cls=AnswerUncertaintyVisit
profiles=[
 ("typesetter","I work as a typesetter.","I enjoy correcting proofs and setting the type by hand.",("proof","type")),
 ("printer","I am a printer.","I like setting type by hand and I like the wages.",("wages","type")),
 ("painter","I spend my evenings painting.","I wanted to paint the light on the water and I liked the colours in the garden.",("water","colour")),
 ("binder","I work as a bookbinder.","I enjoy repairing damaged spines and sewing the sections.",("spine","sew")),
 ("hobby","I spend my evenings bookbinding.","I like sewing the sections and repairing damaged spines.",("sew","spine"))]
counts=collections.Counter()
with (Path(sys.argv[1])/f"adaptive-{arm}.jsonl").open("x") as f:
 for name,q,answer,needles in profiles:
  v=cls(Individual(),name)
  for i in range(3):
   r,t=v.turn(q); counts[t["route"]]+=1
   f.write(json.dumps(dict(visitor=name,turn=i+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
   if i==0:q=answer
   elif i==1:q="Good evening." if all(x in r.lower() for x in needles) else "I was answering your question."
print(arm,dict(counts))
