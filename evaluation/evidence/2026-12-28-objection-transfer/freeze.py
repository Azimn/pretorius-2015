"""New ordinary parallel objections. Freeze before running the baseline."""
from pathlib import Path
import json
p=Path(__file__).parent
data={
"discovery named for its sponsor": ("But surely the sponsor supplied the money.", "But the sponsor bought the equipment."),
"perfectly obedient experiment": ("But surely it is good when the experiment agrees.", "But agreement is surely a good thing."),
"apprentice who talks back": ("But the boy might be wrong.", "But the apprentice could be wrong."),
"discoveries made by amateurs": ("But the professors know more about the subject.", "But a professor has more training."),
"genteel coercion": ("But the gentleman had an alternative.", "But surely he had some choice."),
"tall tower as a place to work": ("But surely the view justifies the climb.", "But the prospect is worth the trouble."),
}
cases={}
for i,(topic,forms) in enumerate(data.items()):
    for j,form in enumerate(forms):
        prefix=["What do you think of "+topic+"?", "Why?"]
        cases[f"target-{i}-{j}"]=prefix+[form,"What would count as evidence?"]
        cases[f"no-reason-{i}-{j}"]=prefix[:1]+[form,"What would count as evidence?"]
        cases[f"quoted-{i}-{j}"]=prefix+['She said, "'+form+'"']
        cases[f"question-{i}-{j}"]=prefix+[form[:-1]+"?"]
        cases[f"compound-{i}-{j}"]=prefix+[form+" What about supper?"]
        cases[f"wrong-topic-{i}-{j}"]=["What do you think of gin before breakfast?","Why?",form]
        cases[f"expired-{i}-{j}"]=prefix+["What do you think of gin before breakfast?",form]
(p/"cases.json").write_text(json.dumps(cases,indent=2)+"\n")
