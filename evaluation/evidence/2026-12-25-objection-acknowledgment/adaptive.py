"""Author-aware interactive visits: actual CLI outputs decide next turns."""
import json,subprocess,sys,tempfile
from pathlib import Path
visits=[
("Lydia",["I have taken up painting.","I wanted to paint the light on the water.","How would you paint it?","But what if I prefer the clouds?"],"Then I shall begin with the sky.",["I meant that the sky will be my subject.","Good evening."],["I am a printer.","Reading the proofs.","Do you read proofs yourself?","But an author can miss his own mistakes.","Fair enough."]),
("Marlow",["I am a printer.","Reading the proofs.","Do you read proofs yourself?","But an author can overlook his own errors."],"I see your point.",["I meant that the author may overlook a mistake.","Good evening."],["I have taken up painting.","I wanted to paint the light on the water.","How would you paint it?","But the light changes too quickly.","I understand."]),
("Dora",["I am a printer.","I enjoy the smell of ink.","Do you like the smell of ink?","But the smell tells you nothing about the impression."],"Quite right.",["I was referring to the smell.","Good evening."],["I am a printer.","I prefer the press.","Do you know anything about printing?","But good type cannot make up for uneven inking.","I still disagree."]),
("Wilfred",["I am a printer.","I prefer the press.","Do you know anything about printing?","But my employer will not replace the worn sorts."],"I see.",["It is the worn sorts that trouble me.","Good evening."],["I have taken up painting.","I wanted to paint the light on the water.","How would you paint it?","But I prefer painting the clouds.","I shall begin with the clouds."]),
]
modes=["hybrid-integrated-reciprocal-objection-offline","hybrid-integrated-objection-acknowledgment-offline"]
with tempfile.TemporaryDirectory() as folder:
 for mode in modes:
  for name,prefix,ack,recovery,continuation in visits:
   p=Path(folder)/(name+mode)
   proc=subprocess.Popen([sys.executable,"evaluation/pach_visit.py","--mode",mode,"--visitor",name,"--output",str(p)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
   def turn(text):
    proc.stdin.write(text+"\n");proc.stdin.flush()
    assert "Pretorius:" in proc.stdout.readline()
    row=json.loads(p.read_text().splitlines()[-1]); print(json.dumps(row,ensure_ascii=False));return row
   for text in prefix: last=turn(text)
   if last["trace"]["route"]!="repair": last=turn(ack)
   if last["trace"]["route"]=="repair":
    for text in recovery: turn(text)
   else:turn("Good evening.")
   for text in continuation: turn(text)
   turn("I must leave.")
   proc.stdin.write("/quit\n");proc.stdin.flush()
   assert proc.wait(timeout=10)==0
