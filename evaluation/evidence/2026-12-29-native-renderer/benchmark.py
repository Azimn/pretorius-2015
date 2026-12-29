import json,subprocess,statistics
out={}
for name,mode,renderer in [('baseline','base','legacy'),('candidate_legacy','candidate','legacy'),('candidate_optin','candidate','pretorius-c99-v1')]:
    out[name]=[]
for _ in range(3):
    for name,mode,renderer in [('baseline','base','legacy'),('candidate_legacy','candidate','legacy'),('candidate_optin','candidate','pretorius-c99-v1')]:
        out[name].append(float(subprocess.check_output(['./'+mode,'--bench',renderer])))
print(json.dumps(dict(cpu_us_per_preparation=out,medians={k:statistics.median(v) for k,v in out.items()},iterations_per_repeat=3000,measurement='clock() process CPU with SQLite savepoint, rollback and SHA256; modern host not Pentium III'),indent=2))
