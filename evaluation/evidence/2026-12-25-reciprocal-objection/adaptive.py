"""Author-aware response-contingent interactive CLI visits, not blind evaluation."""
import json,subprocess,sys,tempfile
from pathlib import Path

visits=[
("Lydia",["I have taken up painting.","I wanted to paint the light on the water.","How would you paint it?","But what if I prefer the clouds?"],"Then I shall begin with the sky.","I meant the clouds."),
("Marlow",["I am a printer.","Reading the proofs.","Do you read proofs yourself?","But an author can overlook his own errors."],"I see your point.","I meant that the author may overlook a mistake."),
("Dora",["I am a printer.","I enjoy the smell of ink.","Do you like the smell of ink?","But the smell tells you nothing about the impression."],"Quite right.","I was referring to the smell."),
("Wilfred",["I am a printer.","I prefer the press.","Do you know anything about printing?","But my employer will not replace the worn sorts."],"I see.","It is the worn sorts that trouble me."),
]
modes=["hybrid-integrated-reciprocal-closure-offline","hybrid-integrated-reciprocal-objection-offline"]
out=[]
with tempfile.TemporaryDirectory() as folder:
 for mode in modes:
  for name,turns,success,retry in visits:
   p=Path(folder)/(name+mode)
   proc=subprocess.Popen([sys.executable,"evaluation/pach_visit.py","--mode",mode,"--visitor",name,"--output",str(p)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
   def turn(text):
    proc.stdin.write(text+"\n");proc.stdin.flush()
    assert "Pretorius:" in proc.stdout.readline()
    return json.loads(p.read_text().splitlines()[-1])
   rows=[turn(t) for t in turns]
   if rows[-1]["trace"]["route"]=="repair":
    rows.append(turn(retry))
   else:
    rows.append(turn(success))
   proc.stdin.write("/quit\n");proc.stdin.flush()
   assert proc.wait(timeout=10)==0
   out.extend(rows)
for row in out: print(json.dumps(row,ensure_ascii=False))
