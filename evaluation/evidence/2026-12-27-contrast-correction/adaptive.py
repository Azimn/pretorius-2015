import collections,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_contrast_decline import ContrastDeclineVisit
arm=sys.argv[2]
cls=ContrastDeclineVisit
if arm=="candidate":
 from pach_contrast_correction import ContrastCorrectionVisit
 cls=ContrastCorrectionVisit
profiles=[
 ("typesetter","I work as a typesetter.","I enjoy correcting proofs on busy days but I enjoy setting the type by hand.","I meant both on quiet days."),
 ("printer","I am a printer.","I like setting type by hand on quiet days but I like the wages.","Actually, both on busy days."),
 ("binder","I work as a bookbinder.","I enjoy repairing damaged spines on quiet days but I enjoy sewing the sections.","I meant both generally."),
 ("hobby","I spend my evenings bookbinding.","I like sewing the sections on busy days but I like repairing damaged spines.","I meant both on busy days.")]
counts=collections.Counter()
with (Path(sys.argv[1])/f"adaptive-{arm}.jsonl").open("x") as f:
 for name,q,answer,correction in profiles:
  v=cls(Individual(),name)
  for i in range(4):
   r,t=v.turn(q); counts[t["route"]]+=1
   f.write(json.dumps(dict(visitor=name,turn=i+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
   if i==0:q=answer
   elif i==1:q=correction if '?' in r else "Good evening."
   elif i==2:q="Good evening." if t["route"]=="contrast_correction" else "I meant both on quiet days."
print(arm,dict(counts))
