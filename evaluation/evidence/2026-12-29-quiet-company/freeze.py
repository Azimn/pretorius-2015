import json
from pathlib import Path
p=Path(__file__).parent
openers=[
"I had an exhausting morning and do not much feel like talking.",
"I had a long day and conversation is a rather mixed blessing tonight.",
"I have had a tiring journey and would prefer a little quiet.",
"I had a wearying evening and don't much feel like talking.",
"I have had a long afternoon and would rather sit quietly.",
"I am rather weary and would prefer a little quiet.",
"I'm tired and would rather sit quietly.",
"I feel worn out and do not much feel like talking.",
"I would appreciate some quiet company.",
"I should like a few minutes of quiet.",
"A little quiet company would be welcome.",
"I would be grateful for a little silence."
]
declines=["I would rather not discuss the details.","I am not ill, merely tired.","I don't much wish to explain.","No need to ask me about it."]
cases={}
for i,q in enumerate(openers):
    cases[f"quiet{i:02}"]=[q,declines[i%4],"What do you think of genteel coercion?","Why?"]
negatives=[
'I had a tiring afternoon and my chest hurts.',
'I am tired and would prefer a little quiet, but I cannot breathe.',
'She said "I would appreciate some quiet company."',
'I would appreciate some quiet company?',
'If I had a long day and would rather sit quietly.',
'I had a long day and would rather sit quietly. Tell me the result of your experiment.',
'I was not tired and would rather sit quietly.',
'I had a long day and would rather not sit quietly.',
'I would appreciate some quiet company with my brother.',
'I have had a long afternoon and would rather sit quietly at home.',
'I would rather not discuss the details.',
'I am not ill, merely tired.',
'I do not wish to discuss the details of the experiment.',
'I should like a few minutes of quiet before testing the apparatus.',
]
for i,q in enumerate(negatives):
    cases[f"negative{i:02}"]=[q,"What do you think of genteel coercion?","Why?"]
for i,q in enumerate(declines):
    cases[f"expiry{i:02}"]=[openers[i],"What do you think of genteel coercion?",q,"What do you think of genteel coercion?","Why?"]
(p/'cases.json').write_text(json.dumps(cases,indent=2)+'\n')
