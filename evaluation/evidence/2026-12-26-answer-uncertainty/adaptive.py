"""Developer visitors; branch on whether the actual answer permits continued disclosure."""
import collections,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_question_comprehension import QuestionComprehensionVisit
from pach_answer_uncertainty import AnswerUncertaintyVisit
profiles=[
 ("typesetter","I work as a typesetter.","I haven't made up my mind.","I enjoy setting type by hand.","Do you set type yourself?","type"),
 ("painter","I spend my evenings painting.","I'm not certain.","I liked the colours in the garden.","Do you paint flowers yourself?","subject"),
 ("binder","I work as a bookbinder.","I can't quite say.","I enjoy repairing damaged spines.","Would you replace a fine old cover?","binding"),
 ("optician","I work as an optician.","I really don't know.","I enjoy grinding lenses.","Do you ever use a microscope?","glass"),
 ("gardener","I spend my evenings gardening.","I haven't decided yet.","I wanted to raise plants from cuttings.","Why not grow them from seed?","plant")]
arm=sys.argv[2];cls=QuestionComprehensionVisit if arm=="prior" else AnswerUncertaintyVisit
counts=collections.Counter()
with (Path(sys.argv[1])/f"adaptive-{arm}.jsonl").open("x") as f:
 for name,q,uncertain,answer,reciprocal,needle in profiles:
  v=cls(Individual(),name)
  for i in range(4):
   r,t=v.turn(q);counts[t["route"]]+=1
   f.write(json.dumps(dict(visitor=name,turn=i+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
   if i==0:q=uncertain
   elif i==1:q=answer if needle in r.lower() else "I would rather not answer."
   elif i==2:q=reciprocal
print(arm,dict(counts))
