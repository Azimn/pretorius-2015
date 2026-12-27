import collections,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_documentary_evidence import DocumentaryEvidenceVisit
try:
 from pach_question_purpose import QuestionPurposeVisit
except ImportError: QuestionPurposeVisit=None
profiles=[
 ("compositor","I work as a typesetter.","Why do you want to know?","I enjoy setting type by hand.","Do you set type yourself?"),
 ("artist","I took up painting.","What made you ask that?","I wanted to paint the light on the water.","Do you paint water yourself?"),
 ("binder","I have taken up binding books.","Why are you interested?","I like repairing damaged spines.","Would you replace a fine old cover?"),
 ("lens","I work as an optician.","Why do you ask?","I enjoy grinding lenses.","Do you ever use a microscope?"),
 ("gardener","I spend my evenings gardening.","Why are you interested?","I wanted to raise plants from cuttings.","Why not grow them from seed?")]
arm=sys.argv[2];cls=DocumentaryEvidenceVisit if arm=="prior" else QuestionPurposeVisit
count=collections.Counter()
with (Path(sys.argv[1])/f"adaptive-{arm}.jsonl").open("x") as f:
 for name,q,reason,answer,reciprocal in profiles:
  v=cls(Individual(),name)
  for i in range(4):
   r,t=v.turn(q);count[t["route"]]+=1
   f.write(json.dumps(dict(visitor=name,turn=i+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
   if i==0:q=reason
   elif i==1:q=answer if "curious" in r.lower() or "interest" in r.lower() or "because" in r.lower() else "I would rather not answer."
   elif i==2:q=reciprocal
print(arm,dict(count))
