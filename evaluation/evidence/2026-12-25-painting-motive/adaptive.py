"""Frozen, author-aware visitors; actual replies condition recovery."""
import json,subprocess,sys,tempfile
from pathlib import Path
visits=[
("Mabel",["I took up painting.","I liked the colours in the garden.","Do you paint flowers yourself?"],"Do you think the shadows should be green?",["I was asking about flowers.","I liked the colours in the garden."],["I must leave."]),
("Nell",["I have taken to painting.","My sister recommended it.","Would you take someone's recommendation?"],"I would rather choose my own subject.",["I was asking about the recommendation.","Good evening."],["I am a printer.","I like the wages.","I must leave."]),
("Ethel",["I have taken up painting.","The colours of the flowers drew me to it.","How would you paint flowers?"],"Should I copy the flower exactly?",["I meant painting the flowers.","Good evening."],["I must leave."]),
("Arthur",["I work as a typesetter.","Setting the type by hand.","Do you set type yourself?"],"I find it rather tiring.",["I meant setting type by hand.","Good evening."],["I must leave."]),
]
with tempfile.TemporaryDirectory() as folder:
 for mode in sys.argv[1:]:
  for name,prefix,follow,recovery,ending in visits:
   p=Path(folder)/(name+mode)
   proc=subprocess.Popen([sys.executable,"evaluation/pach_visit.py","--mode",mode,"--visitor",name,"--output",str(p)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
   def turn(text):
    proc.stdin.write(text+"\n");proc.stdin.flush();assert "Pretorius:" in proc.stdout.readline()
    row=json.loads(p.read_text().splitlines()[-1]);print(json.dumps(row,ensure_ascii=False));return row
   for text in prefix: last=turn(text)
   if last["trace"]["route"]=="repair":
    for text in recovery: turn(text)
   else: turn(follow)
   for text in ending:turn(text)
   proc.stdin.write("/quit\n");proc.stdin.flush();assert proc.wait(timeout=10)==0
