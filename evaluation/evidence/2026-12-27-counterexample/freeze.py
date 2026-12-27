import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach_opinions500 import BANK
from test_pach_opinion_challenge import CASES
claims=[
("The sponsor made the decisive observation himself.","The sponsor himself made the decisive observation."),
("The second trial gave the opposite result.","The second trial produced the opposite result."),
("The apprentice found a crack in the vessel.","The apprentice noticed a crack in the vessel."),
("A second observer obtained the same result.","A second observer reproduced the result."),
("He refused and kept his lodging.","He declined and kept his lodging."),
("The instrument reached the top undamaged.","The instrument arrived at the top undamaged."),
]
rows={}
for i,(topic,objection,variant) in enumerate(CASES):
    prefix=["What do you think of "+BANK[topic].topic+"?","Why?",variant]
    c,v=claims[i]
    for kind,question in (("criterion","What would convince you?"),("example","Can you give me a concrete example?")):
        p=prefix+[question]
        rows[f"{i}-{kind}-claim"]=p+[c]
        rows[f"{i}-{kind}-variant"]=p+[v,c]
    p=prefix+["What would count as evidence?"]
    for label,s in (("quoted",['"'+c+'"']),("question",[c[:-1]+"?"]),("negated",["I doubt that "+c[0].lower()+c[1:]]),("compound",[c+" What about supper?"]),("pivot",["What do you think of gin before breakfast?",c]),("wrongtopic",[claims[(i+1)%6][0]])):
        rows[f"{i}-control-{label}"]=p+s
    rows[f"{i}-control-no-proof"]=prefix+[c]
Path(__file__).with_name("cases.json").write_text(json.dumps(rows,indent=2)+"\n")
