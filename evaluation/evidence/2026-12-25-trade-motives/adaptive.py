"""Frozen author-aware interactive visitors; not independent human ratings."""
import json,subprocess,sys,tempfile
from pathlib import Path
visits=[
("Clifford",["I am a bookbinder.","I enjoy sewing the sections."],"Do you care how a book is bound?",["I was answering your question.","I enjoy sewing the sections."],["Good evening.","I must leave."]),
("Violet",["I work as an optician.","I like grinding lenses."],"Do you use a microscope?",["I was answering you.","I like grinding lenses."],["I must leave."]),
("Agatha",["I have taken up gardening.","I wanted to raise plants from cuttings."],"Why not raise them from seed?",["I meant that I grow plants from cuttings.","Good evening."],["I must leave."]),
("Harold",["I spend my evenings binding books.","I like repairing damaged spines."],"Would you replace a fine old cover?",["I was answering your question.","I like repairing damaged spines."],["I must leave."]),
]
with tempfile.TemporaryDirectory() as folder:
 for mode in sys.argv[1:]:
  for name,prefix,follow,recovery,ending in visits:
   p=Path(folder)/(name+mode)
   proc=subprocess.Popen([sys.executable,"evaluation/pach_visit.py","--mode",mode,"--visitor",name,"--output",str(p)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
   def turn(text):
    proc.stdin.write(text+"\n");proc.stdin.flush();assert "Pretorius:" in proc.stdout.readline()
    row=json.loads(p.read_text().splitlines()[-1]);print(json.dumps(row,ensure_ascii=False));return row
   for text in prefix:last=turn(text)
   if last["trace"]["route"]=="repair":
    for text in recovery:turn(text)
   else:turn(follow)
   for text in ending:turn(text)
   proc.stdin.write("/quit\n");proc.stdin.flush();assert proc.wait(timeout=10)==0
