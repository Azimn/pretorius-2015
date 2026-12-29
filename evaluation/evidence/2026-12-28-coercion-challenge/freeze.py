import json,pathlib
P=pathlib.Path(__file__).resolve().parent
topic="What do you think of genteel coercion?"
reason=["Why?","Could you explain the reasoning behind that?","I don't quite follow your reasoning."]
forms=["But he offered him a choice.","But he did offer him a choice.","But he was given a choice.","But the gentleman had a choice.","But he did have a choice."]
cases={}; expected={}
for i,r in enumerate(reason):
 for j,f in enumerate(forms):
  n=f"positive-{i}-{j}"; cases[n]=[topic,r,f,"What would convince you?"]; expected[n]=2
for label,raw in {"quoted":'He said, "But he offered him a choice."',"negated":"But he never offered him a choice.","question":"But he offered him a choice?","compound":"But he offered him a choice. What about supper?","external":"But he offered him a choice of wine.","existing":"But he offered a choice."}.items():
 cases["control-"+label]=[topic,reason[0],raw];expected["control-"+label]=None
for label,turns in {"fresh":[forms[0]],"without-reason":[topic,forms[0]],"other-topic":["What do you think of apprentice who talks back?","Why?",forms[0]],"expired":[topic,"Why?","What do you think of gin before breakfast?",forms[0]],"repeat":[topic,"Why?","But he offered a choice.",forms[0]]}.items():
 cases["control-"+label]=turns;expected["control-"+label]=None
(P/"cases.json").write_text(json.dumps(cases,indent=2)+"\n")
(P/"expected.json").write_text(json.dumps(expected,indent=2)+"\n")
