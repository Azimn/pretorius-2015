import collections,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_contextual_motives import ContextualMotivesVisit
arm=sys.argv[2]
if arm=="candidate":
 from pach_contrast_clarification import ContrastClarificationVisit
 cls=ContrastClarificationVisit
else: cls=ContextualMotivesVisit
profiles=[
 ("typesetter","I work as a typesetter.","I enjoy correcting proofs on busy days but I enjoy setting the type by hand.","On quiet days.","type"),
 ("printer","I am a printer.","I like setting type by hand on quiet days but I like the wages.","Generally.","wages"),
 ("binder","I work as a bookbinder.","I enjoy repairing damaged spines on quiet days but I enjoy sewing the sections.","On busy days.","sewing"),
 ("hobby","I spend my evenings bookbinding.","I like sewing the sections on busy days but I like repairing damaged spines.","Generally.","spines")]
counts=collections.Counter()
with (Path(sys.argv[1])/f"adaptive-{arm}.jsonl").open("x") as f:
 for name,q,answer,qualifier,needle in profiles:
  v=cls(Individual(),name)
  for i in range(4):
   r,t=v.turn(q); counts[t["route"]]+=1
   f.write(json.dumps(dict(visitor=name,turn=i+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
   if i==0:q=answer
   elif i==1:q=qualifier if '?' in r and needle in r.lower() else "I was answering your question."
   elif i==2:q="Good evening."
print(arm,dict(counts))
