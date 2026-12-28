import json,hashlib
from pathlib import Path
p=Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-evidence-intent/cases.json').read_text())
pos={
'observation':['Have you witnessed that yourself?','Did you examine the finding personally?','Was that your own observation?','Have you seen it with your own eyes?'],
'established':['Has the claim been verified?','Is that actually proven?','Has the result been established?','Do we know that for certain?'],
'testimony':['Are you taking my word for it?','Is that based on my report?','Are you relying on what I told you?','Does that rest on my account?']}
neg=['Did I see that myself?','Have you seen my garden?','Have you not examined that yourself?','Is the sponsor reliable?','Is that verified? Fetch the notes.','Are you relying on the sponsor?','What would convince you?','Are you taking my word for it and the sponsor?','"Have you witnessed that yourself?"','Did you see that yourself yesterday?']
cases={}
for i in range(6):
 for kind in ('report','counter','unknown'):
  base=old[f'{i}-{kind}-fresh-0'][:-2]
  for group,qs in pos.items():
   for j,q in enumerate(qs):cases[f'{i}-{kind}-{group}-{j}']=base+[q,'What would count as proof?']
  for j,q in enumerate(neg):cases[f'{i}-{kind}-negative-{j}']=base+[q]
  cases[f'{i}-{kind}-unbound']=base+['What do you think of gin before breakfast?',pos['observation'][0]]
  cases[f'{i}-{kind}-repeat']=base+[pos['observation'][0],pos['established'][0]]
data=json.dumps(cases,indent=2)+'\n';(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
