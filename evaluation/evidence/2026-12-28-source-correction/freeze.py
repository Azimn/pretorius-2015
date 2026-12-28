import json,hashlib
from pathlib import Path
p=Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-source-intent/cases.json').read_text())
cases={}
positive=['Are you relying on what I told you?','Are you depending on what I told you?']
controls=['I told you that the conclusion was premature. What difference does that make?','I already told you this.','You misunderstood me.','Are you relying on what I told you and the sponsor?','Are you relying on what I told you? I told you the result was wrong.','Are you relying on my account?','Is that actually established?']
for i in range(6):
 for kind in ('report','counter','unknown'):
  base=old[f'{i}-{kind}-fresh-0'][:-2] if f'{i}-{kind}-fresh-0' in old else old[f'{i}-{kind}-observation-0'][:-2]
  for j,q in enumerate(positive):
   cases[f'{i}-{kind}-positive-{j}']=base+[q,'What would count as proof?','What do you think of gin before breakfast?']
   cases[f'{i}-{kind}-expired-{j}']=base+['What do you think of gin before breakfast?',q]
   cases[f'{i}-{kind}-mixed-{j}']=base+[q,'I told you that the conclusion was premature. What difference does that make?','What would count as proof?']
  for j,q in enumerate(controls):cases[f'{i}-{kind}-control-{j}']=base+[q,'What would count as proof?']
for j,q in enumerate(positive):cases[f'fresh-{j}']=[q]
data=json.dumps(cases,indent=2)+'\n'
(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
