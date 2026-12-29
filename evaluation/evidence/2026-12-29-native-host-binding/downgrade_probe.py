import sys, json, tempfile, subprocess
from pathlib import Path
import runner as r
base,on=sys.argv[1:]
for c in [x for x in json.loads((r.D/'fixture.json').read_text()) if x['id'] in ('rosa-direct','condition-control')]:
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/'db';sel,other=r.setup(path,c)
        subprocess.run([on,'prepare',str(path)],check=True,capture_output=True)
        before=path.read_bytes()
        p=subprocess.run([base,'ack',str(path)],capture_output=True,text=True)
        state,_,i=r.state(path)
        print(json.dumps(dict(case=c['id'],old_binary_exit=p.returncode,policy_status=state['status'],incoming_status=i[sel]['status'],db_unchanged=path.read_bytes()==before)))
