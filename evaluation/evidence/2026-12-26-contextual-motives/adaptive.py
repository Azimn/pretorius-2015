import collections,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_mixed_motives import MixedMotivesVisit
arm=sys.argv[2]
if arm=="candidate":
 from pach_contextual_motives import ContextualMotivesVisit
 cls=ContextualMotivesVisit
else: cls=MixedMotivesVisit
profiles=[
 ("typesetter","I work as a typesetter.","I enjoy correcting proofs on busy days but I enjoy setting the type by hand on quiet days.",("proof","type","quiet","busy")),
 ("printer","I am a printer.","I like the wages on busy days but I like setting type by hand on quiet days.",("wages","type","busy","quiet")),
 ("binder","I work as a bookbinder.","I enjoy repairing damaged spines on quiet days but I enjoy sewing the sections on busy days.",("spine","sew","quiet","busy")),
 ("hobby","I spend my evenings bookbinding.","I like sewing the sections on busy days but I like repairing damaged spines on quiet days.",("sew","spine","busy","quiet"))]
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
