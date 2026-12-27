import importlib.util, json
from pathlib import Path
D=Path(__file__).resolve().parent
V=D.parent/'2026-12-16-vocative-recognition'
s=importlib.util.spec_from_file_location('donor_replay',V/'run.py')
h=importlib.util.module_from_spec(s);s.loader.exec_module(h)
from pach_movement_ellipsis import MovementEllipsisVisit
from pach_position_loss import PositionLossVisit
def pull(n):
    rows=h.rows(D/f'{n}.jsonl')
    for r in rows:
        r.pop('mode')
        assert r['trace']['calls']==0
        r['trace'].pop('elapsed_ms',None)
    return rows
a,b=map(pull,['before','after'])
assert len(a)==len(b)
wins=[]
for x,y in zip(a,b):
    assert (x['visitor'],x['turn'],x['input'])==(y['visitor'],y['turn'],y['input'])
    if x==y: continue
    if y['visitor']=='repeat' and y['turn']==5:
        assert x['trace']==y['trace'] and y['trace']['route']=='repair'
        continue
    t=y['trace']
    assert x['trace']['route']=='repair' and t['route']=='sensory_followthrough'
    assert t['experimental_control']=='position' and t['stage']=='reported_result'
    assert t['report']['modality']=='light' and t['report']['source']=='visitor_report'
    assert t['proposed_cause']=='a reflection' and not t['cause_confirmed']
    wins.append((y['visitor'],y['turn']))
assert wins==[(n,4) for n in ('vanished','disappeared','gone','angle','repeat')]
print(f'{len(a)} fixed CLI turns; five repairs replaced, one repeated repair changed wording only.')
for file,count in [(V/'legacy-after.jsonl.gz',360),(D.parent/'2026-12-16-knock-negative/after.jsonl',45),(D.parent/'2026-12-16-movement-ellipsis/after.jsonl',55),(D.parent/'2026-12-16-knock-report/after.jsonl',24)]:
    cases=h.source_cases(file)
    x,y=(h.execute(cls,cases) for cls in (MovementEllipsisVisit,PositionLossVisit))
    assert len(x)==count and x==y
    print(f'{count} matched control replies and non-timing traces unchanged.')
