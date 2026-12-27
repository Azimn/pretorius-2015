"""Author-aware adaptive examples; not independent human acceptance."""
import collections,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_question_purpose import QuestionPurposeVisit
from pach_question_comprehension import QuestionComprehensionVisit
profiles=[
 ("typesetter","I work as a typesetter.","Would you rephrase that?","I enjoy setting type by hand.","Do you set type yourself?","printed"),
 ("painter","I spend my evenings painting.","I do not understand your question.","I liked the colours in the garden.","Do you paint flowers yourself?","brush"),
 ("binder","I work as a bookbinder.","Could you put that another way?","I enjoy repairing damaged spines.","Would you replace a fine old cover?","binding"),
 ("optician","I work as an optician.","Could you explain your question?","I enjoy grinding lenses.","Do you ever use a microscope?","lenses"),
 ("gardener","I spend my evenings gardening.","I don't understand the question.","I wanted to raise plants from cuttings.","Why not grow them from seed?","plants")]
arm=sys.argv[2];cls=QuestionPurposeVisit if arm=="prior" else QuestionComprehensionVisit
counts=collections.Counter()
with (Path(sys.argv[1])/f"adaptive-{arm}.jsonl").open("x") as f:
 for name,q,clarification,answer,reciprocal,needle in profiles:
  v=cls(Individual(),name)
  for i in range(4):
   r,t=v.turn(q);counts[t["route"]]+=1
   f.write(json.dumps(dict(visitor=name,turn=i+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
   if i==0:q=clarification
   elif i==1:q=answer if needle in r.lower() else "I would rather not answer."
   elif i==2:q=reciprocal
print(arm,dict(counts))
