"""Run in research/minima with repository root and upstream ELIZA directory as arguments."""
import sys,subprocess,json,random,collections
from pathlib import Path
root,donor=map(Path,sys.argv[1:])
sys.path[:0]=[str(root),str(donor)]
from pach import Individual
from pach_unified import RecollectionVisit
from eliza import Eliza
d=root/'evaluation/evidence/2026-12-27-visitor-review'
def read(name):
 return [json.loads(s) for s in (d/(name+'.jsonl')).read_text().splitlines()]
for name in ['before','after','fresh']:
 rows=read(name)
 print(name,len(rows),sum(x['route']=='repair' for x in rows),collections.Counter(x['relevance'] for x in read('relevance') if x['transcript']==name))
def start(kind):
 if kind=='P':
  v=RecollectionVisit(Individual(),'Guest')
  def answer(q):
   r,t=v.turn(q);return r,t['route']
  return answer
 if kind=='E':
  e=Eliza();e.load(str(donor/'doctor.txt'))
  return lambda q:(e.respond(q),'script')
 p=subprocess.Popen(['./bare'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
 def ask(q):
  p.stdin.write(q+'\n');p.stdin.flush()
  r=p.stdout.readline().strip()
  return r,'repair' if r=='Could you rephrase that?' else 'other'
 return ask
prompts=[
'I went stargazing with my sister, but she left early.',
'She said the moon was following her. Should I charge it rent?',
'By she I meant my sister.',
'Have you ever changed your mind about someone?',
'I disagree. What convinced you?',
'Back to the sky, what did I say she did?',
'I enjoy sailing.',
'Actually, I dislike sailing.',
'I like clay.',
'Do I enjoy sailing?',
'My friend lent me a compass and a map. I lost it.',
'Which one did you think I meant?',
'Hardly ever, unless it rains.',
'Do you have an interest outside work?',
'What do you mean by that?']
random.seed(90431)
with open('visits.jsonl','w') as log:
 for kind in 'PEM':
  for section in ['after','fresh','drift']:
   scene=None;outputs=[];repairs=0
   for i,row in enumerate(read(section) if section!='drift' else [{}]*60):
    if scene!=row.get('scene','Guest'):
     scene=row.get('scene','Guest');ask=start(kind)
    if section=='drift':
     q=prompts[i//4] if i%4==0 else ('What are you asking me?' if outputs[-1].endswith('?') else 'Why do you say that?' if i%4==1 else 'Could you give an example?' if i%4==2 else 'How does that relate to my story?')
    else:q=row['input']
    r,route=ask(q)
    if kind=='P' and section!='drift':assert (r,route)==(row['reply'],row['route'])
    outputs.append(r);repairs+=route=='repair'
    print(json.dumps([kind,section,scene,i+1,q,r,route],ensure_ascii=False),file=log)
   print(kind,section,len(outputs),repairs if kind!='E' else 'NA',len(set(outputs)))
