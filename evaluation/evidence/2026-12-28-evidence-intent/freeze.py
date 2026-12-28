from pathlib import Path
import json,hashlib
p=Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-evidence-threshold/cases.json').read_text())
# Fresh phrasings frozen before implementation. Separate development probes and contrasts.
positive=['What sort of evidence would persuade you?', 'What would you require as evidence?', 'What remains to be established?', 'How might we prove it?', 'What would make this account convincing?', 'What would you need to see?', 'How could we verify that?']
development=['What might convince you?', 'What evidence would you need?', 'What do we still need to establish?', 'What would make the report credible?', 'What would you look for?', 'How could we establish the truth of it?']
negative=['What would convince the sponsor?', 'What evidence would you not need?', 'What would make the concert credible?', 'What would you look for in a painting?', 'What would convince you? Fetch the notes.', '"What would convince you?"', 'Would you prove it tomorrow?', 'What did you see?', 'What would convince you and the sponsor?', 'What evidence did you receive?']
cases={}
for i in range(6):
 for kind in ('report','counter','unknown'):
  base=old[f'{i}-{kind}-direct-proof'][:-1]
  for group,qs in [('fresh',positive),('development',development),('negative',negative)]:
   for j,q in enumerate(qs):cases[f'{i}-{kind}-{group}-{j}']=base+[q]
  cases[f'{i}-{kind}-unbound']=base+['What do you think of gin before breakfast?',positive[0]]
  cases[f'{i}-{kind}-repeat']=base+[positive[0],positive[1]]
data=json.dumps(cases,indent=2)+'\n';(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
