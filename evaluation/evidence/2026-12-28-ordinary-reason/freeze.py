import json,sys,pathlib
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P.parents[2]))
from pach_opinion_reason import REASONS
from pach_opinion_challenge import CHALLENGES
from pach_opinions500 import BANK
QUESTIONS=["What's the reason for that opinion?","Would you say a little more about your reasons?","Could you explain the reasoning behind that?","I'm curious how you came to that conclusion.","I don't quite follow your reasoning."]
OBJECTIONS={
 "discovery named for its sponsor":"But the sponsor paid for the apparatus.",
 "perfectly obedient experiment":"But agreement is a good result.",
 "apprentice who talks back":"But the apprentice could be mistaken.",
 "discoveries made by amateurs":"But professors have more training.",
 "genteel coercion":"But he offered him a choice.",
 "tall tower as a place to work":"But the view is worth the stairs."
}
cases={};expected={}
def add(name,turns,topic=None,ix=None,challenge=False):
 cases[name]=turns;expected[name]={'topic':topic,'reason_index':ix,'challenge':challenge}
for i,topic in enumerate(REASONS):
 q="What do you think of "+topic+"?"
 for j,r in enumerate(QUESTIONS):
  tail=[OBJECTIONS[topic],"What would convince you?"] if topic in OBJECTIONS else ["What do you think of gin before breakfast?"]
  add(f'{i}-direct-{j}',[q,r,*tail],topic,1,topic in OBJECTIONS)
  add(f'{i}-ack-{j}',[q,"I see your point.",r,*tail],topic,2,topic in OBJECTIONS)
 for label,tail in {
  'quote':['He said, "Could you explain the reasoning behind that?"'],
  'negated':["Don't explain the reasoning behind that."],
  'compound':["Could you explain the reasoning behind that? What about tea?"],
  'expired':["What is the weather?",QUESTIONS[0]],
  'already-reasoned':['Why?',QUESTIONS[0]],
  'original':['Why?'],
  'unrelated':['Could you explain the reasoning behind the price of bread?']
 }.items():add(f'{i}-control-{label}',[q,*tail])
for j,r in enumerate(QUESTIONS):add(f'fresh-{j}',[r])
unknown=next(k for k in BANK if k not in REASONS)
for j,r in enumerate(QUESTIONS):add(f'unknown-{j}',["What do you think of "+unknown+"?",r])
(P/'cases.json').write_text(json.dumps(cases,indent=2)+'\n')
(P/'expected.json').write_text(json.dumps(expected,indent=2)+'\n')
