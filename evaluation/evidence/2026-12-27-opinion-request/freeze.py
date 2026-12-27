import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach_opinions500 import BANK
forms=["What are your thoughts on {}?","What is your take on {}?","May I ask your opinion of {}?","How do you regard {}?"]
groups={}
for c in BANK.values():groups.setdefault(c.group,[]).append(c.topic)
cases={}
# 4 previously unprobed topics in every group; no cherry-picking on routing.
for gi,(group,topics) in enumerate(sorted(groups.items())):
 for i,topic in enumerate(topics[4:8]):
  cases[f"{group}-{i}"]=[forms[(gi+i)%4].format(topic),"I see your point.","Good evening."]
cases.update({
"canonical":["What do you think of a polished instrument?","Why do you say that?"],
"unknown":["What are your thoughts on the invisible purple clock?"],
"quotation":['"What are your thoughts on a polished instrument?"'],
"negated":["What are not your thoughts on a polished instrument?"],
"hypothetical":["If you were my assistant, what are your thoughts on a polished instrument?"],
"multiple":["What are your thoughts on a polished instrument? Fetch my coat."],
"question-about-self":["May I ask your opinion of my polished instrument?"],
"compound-topic":["What are your thoughts on a polished instrument and a repaired clock?"],
"unrelated":["What is your take on my missing letter?"],
"partial":["How do you regard a polished instrument with a missing dial?"],
"punctuation":["What are your thoughts on a polished / instrument?"],
"trailing":["May I ask your opinion of a polished instrument if it is mine?"],
"second-question":["What are your thoughts on a polished instrument? What time is it?"],
"imperative":["May I ask your opinion of a polished instrument and then command you to fetch it?"],
"non-question":["What are your thoughts on a polished instrument."],
})
Path(__file__).with_name("cases.json").write_text(json.dumps(cases,indent=2)+"\n")
