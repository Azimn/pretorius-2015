from pathlib import Path
import json,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_two_axis_testimony import TwoAxisTestimonyVisit
from pach_axis_correction import AxisCorrectionVisit
from pach_testimony_release import TestimonyReleaseVisit
from pach_testimony_reentry import TestimonyReentryVisit
from pach_habit_release_custody import HabitReleaseCustodyVisit
from pach_two_suspensions import TwoSuspensionsVisit
from pach_criteria_verification import CriteriaVerificationVisit
from pach_competing_reports import CompetingReportsVisit
from pach_source_dependence import SourceDependenceVisit
from pach_observation_dispute import ObservationDisputeVisit
from pach_competing_reports import CompetingReportsVisit
from pach_source_dependence import SourceDependenceVisit
from pach_observation_dispute import ObservationDisputeVisit
from pach_unresolved_return import UnresolvedReturnVisit
from pach_reopened_reassessment import ReopenedReassessmentVisit
from pach_source_status import SourceStatusVisit
from pach_evidence_threshold import EvidenceThresholdVisit
from pach_reassess_repeat import ReassessRepeatVisit
from pach_unresolved_return import UnresolvedReturnVisit
from pach_reopened_reassessment import ReopenedReassessmentVisit
from pach_source_status import SourceStatusVisit
from pach_evidence_threshold import EvidenceThresholdVisit
from pach_reassess_repeat import ReassessRepeatVisit
root=pathlib.Path(__file__).resolve().parents[1]
count=0; changed=[]; skipped=[]
for p in sorted(root.glob('*/*.json')):
    if p.parent==pathlib.Path(__file__).parent or p.name not in ('cases.json','probes.json','ack_cases.json','transfer.json'):continue
    data=json.loads(p.read_text())
    if not isinstance(data,dict):skipped.append(str(p.relative_to(root)));continue
    for name,turns in data.items():
        if not isinstance(turns,list) or not all(isinstance(x,str) for x in turns):
            skipped.append(str(p.relative_to(root))+':'+name);continue
        a,b=HabitReleaseCustodyVisit(Individual(),name),TwoSuspensionsVisit(Individual(),name)
        for q in turns:
            x,t=a.turn(q);y,u=b.turn(q)
            t.pop('elapsed_ms',None);u.pop('elapsed_ms',None)
            count+=1
            if (x,t)!=(y,u):changed.append([str(p.relative_to(root)),name,q,x,y])
print(json.dumps(dict(turns=count,changed=changed,skipped=skipped),indent=2))
