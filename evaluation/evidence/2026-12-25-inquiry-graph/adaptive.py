"""Author-aware live visitor script, not human evaluation."""
import json,subprocess,sys,tempfile
from pathlib import Path
visits=[
 ("Clifford",["I am a bookbinder.","I enjoy sewing the sections.","Do you care how a book is bound?"],"Would you choose leather or cloth?",["Good evening."]),
 ("Violet",["I work as an optician.","I like grinding lenses.","Do you use a microscope?"],"What makes a lens give a clear image?",["Good evening."]),
 ("Agatha",["I have taken up gardening.","I wanted to raise plants from cuttings.","Why not raise them from seed?"],"Would you try cuttings from a rose?",["Good evening."]),
 ("Harold",["I spend my evenings binding books.","I like repairing damaged spines.","Would you replace a fine old cover?"],"What if the leather is brittle?",["Good evening."]),
]
with tempfile.TemporaryDirectory() as folder:
 for mode in sys.argv[1:]:
  for name,prefix,follow,ending in visits:
   p=Path(folder)/(name+mode)
   proc=subprocess.Popen([sys.executable,"evaluation/pach_visit.py","--mode",mode,"--visitor",name,"--output",str(p)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
   def turn(text):
    proc.stdin.write(text+"\n");proc.stdin.flush();assert "Pretorius:" in proc.stdout.readline()
    row=json.loads(p.read_text().splitlines()[-1]);print(json.dumps(row,ensure_ascii=False));return row
   for text in prefix:last=turn(text)
   if last["trace"]["route"]=="trade_reciprocal":
    last=turn(follow)
    if last["trace"]["route"]=="trade_followthrough":
     last=turn({"Clifford":"Is gilt decoration important to you?","Violet":"How would you test the definition?","Agatha":"What if the cutting dies?","Harold":"What part would you preserve?"}[name])
     if last["trace"]["route"]=="trade_inquiry":
      last=turn({"Clifford":"Would you sacrifice the sewing for the decoration?","Violet":"Would more magnification settle it?","Agatha":"Would you try again?","Harold":"Would you replace the damaged joint?"}[name])
      if last["trace"]["route"]=="trade_inquiry":
       last=turn({"Clifford":"Would tighter sewing be better?","Violet":"Would you use the same ruled plate?","Agatha":"What condition would you change first?","Harold":"Would you retain a damaged board?"}[name])
       if last["trace"].get("inquiry_stage")==2:
        turn({"Clifford":"How would you judge the thickness of the thread?","Violet":"Would you use the instrument in daylight?","Agatha":"What if it rots instead?","Harold":"What would you do if the board has split?"}[name])
   else:turn("I was asking you a question.")
   for text in ending:turn(text)
   proc.stdin.write("/quit\n");proc.stdin.flush();assert proc.wait(timeout=10)==0
