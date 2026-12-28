from pathlib import Path
import json,hashlib
p=Path(__file__).parent
old=json.loads((p.parent/'2026-12-28-report-revision/cases.json').read_text())
cases={}
for i in range(6):
 for a,b in [('report','counter'),('counter','report')]:
  for stage in ('assessment','source','threshold'):
   base=old[f'{i}-{a}-{stage}-positive-{b}']
   stem=base[:-4];statement=base[-4][12:]
   for j,lead in enumerate(('A second account says: ','Another witness reports: ')):
    cases[f'{i}-{a}-{stage}-positive-{j}']=stem+[lead+statement,'Which account do you believe?','Have you verified either account?','What do you think of gin before breakfast?']
   for j,q in enumerate((statement,'A second account says: '+old[f'{i}-{a}-{stage}-positive-unknown'][-4][12:],'Another witness reports: '+old[f'{(i+1)%6}-{a}-{stage}-positive-{b}'][-4][12:],'A second account says: '+statement+' I insist you agree.')):
    cases[f'{i}-{a}-{stage}-control-{j}']=stem+[q,'Which account do you believe?','Have you verified either account?']
   cases[f'{i}-{a}-{stage}-expired']=stem+['What do you think of gin before breakfast?','A second account says: '+statement,'Which account do you believe?']
   cases[f'{i}-{a}-{stage}-ambiguous']=stem+['A second account says: '+statement,'Do you agree?','Which account do you believe?']
   cases[f'{i}-{a}-{stage}-fresh']=['A second account says: '+statement,'Which account do you believe?']
data=json.dumps(cases,indent=2)+'\n';(p/'cases.json').write_text(data);(p/'freeze.sha256').write_text(hashlib.sha256(data.encode()).hexdigest()+'  cases.json\n')
