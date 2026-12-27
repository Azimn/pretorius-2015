import importlib.util,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent
V=D.parent/'2026-12-16-vocative-recognition'
spec=importlib.util.spec_from_file_location('replay',V/'run.py')
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
from pach_knock_report import KnockReportVisit
from pach import Individual
stem=["I heard a faint knock from the passage, Doctor.","Perhaps it was an echo, Doctor.","Would a carpet soften the echo, Doctor?","It sounded fainter with the carpet laid, Doctor."]
target="There wasn't another knock after it."
cases={"adjacent":stem+[target],"first person":stem+["I heard only one knock, Doctor."],
"quoted":stem+['She said "there was no second knock."'],"question":stem+["There was no second knock?"],
"compound":stem+["There was no second knock. May I take a chair?"],
"wrong sound":stem+["There was no second hum."],"qualified":stem+["I may not have heard a second knock."],
"interrupted":stem+["May I take a chair?",target],"unprompted":[target],
"changed modality":["I saw a white light in the window, Doctor.","Perhaps it was a reflection, Doctor.",target]}
def run(cls):return h.execute(cls,cases)
if sys.argv[1]=='before': h.save(D,'before.jsonl',run(KnockReportVisit));sys.exit()
from pach_knock_report import KnockNegativeVisit
actual=run(KnockNegativeVisit);old=h.rows(D/'before.jsonl')
h.save(D,'after.jsonl',actual)
assert len(old)==len(actual)
changed=[b for a,b in zip(old,actual) if a!=b]
assert [x['visitor'] for x in changed]==['adjacent','first person']
for x in changed:
 t=x['trace']
 assert t['route']=='knock_negative' and t['heard_second_knock'] is False and t['cause_confirmed'] is False
 assert t['report']['source']=='visitor_report'
print(f'{len(old)} matched turns: {len(changed)} repairs resolved; all guard cases unchanged; zero model calls.')
prior=h.source_cases(V/'legacy-after.jsonl.gz')
assert len(h.execute(KnockReportVisit,prior))==360
assert h.execute(KnockReportVisit,prior)==h.execute(KnockNegativeVisit,prior)
print('360 older matched controls unchanged.')
