import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from test_pach_opinion_challenge import CASES
from test_pach_counterexample import CLAIMS
from pach_opinions500 import BANK
positives=["I saw it myself.","I read it in the laboratory register.","I was told by a witness.","I do not know where the account came from."]
negative=["I did not see it myself.","I might have read it in the register.","Did you see it yourself?","I saw the garden myself.","I saw it myself; what about supper?",'"I saw it myself."']
rows={}
for i,(topic,_,objection) in enumerate(CASES):
 p=["What do you think of "+BANK[topic].topic+"?","Why?",objection,"What would convince you?",CLAIMS[i]]
 for j,s in enumerate(positives):
  rows[f"source-{i}-{j}"]=p+[s]
  rows[f"expired-{i}-{j}"]=p+["Never mind.",s]
  rows[f"no-claim-{i}-{j}"]=p[:-1]+[s]
 for j,s in enumerate(negative):rows[f"negative-{i}-{j}"]=p+[s]
Path(__file__).with_name("cases.json").write_text(json.dumps(rows,indent=2)+"\n")
