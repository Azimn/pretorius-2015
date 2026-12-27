import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from test_pach_opinion_challenge import CASES
from pach_opinions500 import BANK
from test_pach_counterexample import CLAIMS
# Combinations of actor, event, object and condition, not free semantic interpretation.
positive=[
["The financier personally observed the discovery first.", "The man paying for it was the first to observe the phenomenon."],
["The repeated trial produced a contrary reading.", "The second experiment yielded a reverse result."],
["The assistant detected a defect in the apparatus.", "The pupil discovered a fault in the vessel."],
["An independent witness recorded identical readings.", "Another observer independently obtained matching figures."],
["He turned down the offer and retained his rooms.", "He declined the invitation and remained in his lodgings."],
["The apparatus arrived upstairs intact.", "The equipment reached the summit without damage."],
]
negative=[
["The financier personally funded the discovery first.","The first to observe the phenomenon was not the sponsor."],
["The repeated trial produced a similar reading.","The second experiment might yield a reverse result."],
["The assistant concealed a defect in the apparatus.","The pupil discovered a fault in the argument."],
["An interested witness recorded identical readings.","Another observer obtained different figures."],
["He accepted the offer and retained his rooms.","He turned down the offer and lost his rooms."],
["The apparatus arrived downstairs intact.","The equipment reached the summit with damage."],
]
rows={}
for i,(topic,_,objection) in enumerate(CASES):
 p=["What do you think of "+BANK[topic].topic+"?","Why?",objection,"What would convince you?"]
 for j,s in enumerate(positive[i]):
  rows[f"new-{i}-{j}"]=p+[s]
  rows[f"quote-{i}-{j}"]=p+['"'+s+'"']
  rows[f"question-{i}-{j}"]=p+[s[:-1]+"?"]
  rows[f"pivot-{i}-{j}"]=p+["Never mind.",s]
  rows[f"without-proof-{i}-{j}"]=p[:-1]+[s]
  rows[f"compound-{i}-{j}"]=p+[s+" What about supper?"]
 for j,s in enumerate(negative[i]):
  rows[f"negative-{i}-{j}"]=p+[s]
 rows[f"wrong-topic-{i}"]=p+[positive[(i+1)%6][0]]
 rows[f"exact-old-{i}"]=p+[CLAIMS[i]]
Path(__file__).with_name("cases.json").write_text(json.dumps(rows,indent=2)+"\n")
