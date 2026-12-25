"""New author-written fixed replay: not blinded, adaptive, or human-rated."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
from pach import Individual
from pach_unified import RecollectionVisit
cases=[
('garden',[('Visitor','You should be an excellent gardener.'),('Visitor','What became of the plant?'),('Visitor','Actually, I meant the explanation.'),('Visitor','What made you change your mind?'),('Visitor','Please no more questions tonight.'),('Visitor','That sounds interesting.'),('Visitor','Good night.')]),
('clock',[('Visitor','Can we discuss repaired clocks?'),('Visitor','Do go on.'),('Visitor','I am not persuaded.'),('Visitor','Tell me more.'),('Visitor','Actually, let us leave clocks alone.'),('Visitor','Do you enjoy painting?')]),
('borrow',[('Henry','I borrowed a measuring glass.'),('Elizabeth','I borrowed a lantern.'),('Henry','Actually, I borrowed a notebook.'),('Henry','@return'),('Henry','What did I borrow?'),('Elizabeth','@return'),('Elizabeth','What did I borrow?'),('Stranger','What did I borrow?'),('Henry','He said I borrowed a violin.'),('Henry','What did I borrow?')]),
('newcomer',[('Guest','Good evening, Doctor. May I come in?'),('Guest','The fog made the journey dreadful.'),('Guest','Do you think curiosity is ever dangerous?'),('Guest','And what makes you say that?'),('Guest','I disagree, but go on.'),('Guest','No more questions tonight.'),('Guest','Tell me something about your work.')])]
rows=[]
for case,turns in cases:
    brain=Individual();visits={}
    for actor,raw in turns:
        if raw=='@return':visits[actor]=RecollectionVisit(brain,actor);continue
        v=visits.setdefault(actor,RecollectionVisit(brain,actor))
        reply,t=v.turn(raw)
        assert v.history[-1]==(raw,reply)
        rows.append({'case':case,'actor':actor,'input':raw,'reply':reply,'route':t.get('route'),'trace':t})
print(json.dumps(rows,ensure_ascii=False,indent=2,default=str))
