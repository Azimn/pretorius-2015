"""Author-aware branching visits; not human or held-out blind ratings."""
import json,subprocess,sys,tempfile
from pathlib import Path
visits=[
 ("Mabel",["I have taken up painting.","I liked the colours in the garden.","How would you paint flowers?","Should I copy the flower exactly?"],"Would you use daylight for the study?","What sort of light would you choose in winter?"),
 ("George",["I have taken up painting.","I liked the colours in the garden.","Do you paint flowers yourself?","Do you think the shadows should be green?"],"Suppose the shadow looks violet?","Would you compare it against a grey card?"),
 ("Philip",["I am a printer.","I like setting type by hand.","Do you set type yourself?","I find it rather tiring."],"Would you deliberately slow down?","How would you discover an error in a proof?")]
with tempfile.TemporaryDirectory() as folder:
 for mode in sys.argv[1:]:
  for name,prefix,q,follow in visits:
   p=Path(folder)/(name+mode)
   proc=subprocess.Popen([sys.executable,"evaluation/pach_visit.py","--mode",mode,"--visitor",name,"--output",str(p)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
   def turn(text):
    proc.stdin.write(text+"\n");proc.stdin.flush();assert "Pretorius:" in proc.stdout.readline()
    row=json.loads(p.read_text().splitlines()[-1]);print(json.dumps(row,ensure_ascii=False));return row
   for text in prefix:turn(text)
   last=turn(q)
   if last["trace"]["route"]=="art_print_inquiry":turn(follow)
   else:turn("I was asking you a question.")
   turn("Good evening.")
   proc.stdin.write("/quit\n");proc.stdin.flush();assert proc.wait(timeout=10)==0
