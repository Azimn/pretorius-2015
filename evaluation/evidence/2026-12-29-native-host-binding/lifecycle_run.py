import sys,json,tempfile,subprocess,sqlite3
from pathlib import Path
import runner as r
base,off,on=sys.argv[1:]
cases={x['id']:x for x in json.loads((r.D/'fixture.json').read_text())}
for lc in json.loads((r.D/'lifecycle_fixture.json').read_text()):
    c=cases[lc['id']]
    with tempfile.TemporaryDirectory() as td:
        db=Path(td)/'db';sel,other=r.setup(db,c)
        def call(binary,op,ok=True):
            p=subprocess.run([binary,op,str(db)],capture_output=True,text=True)
            assert (p.returncode==0)==ok,(c['id'],op,binary,p.stderr)
        call(on,'prepare');p,e,i=r.state(db)
        assert p['lifecycle_version']==2
        before=db.read_bytes()
        for op in ('preview','ack'):
            call(base,op,False);assert db.read_bytes()==before
        # Both metadata rewrites must fail in the new binary.
        for mutation in ("json_set(value,'$.lifecycle_version',1)","json_set(value,'$.reply_renderer','future-version')","json_remove(value,'$.reply_renderer')","json_set(value,'$.lifecycle_version',3)","json_set(value,'$.lifecycle_version',4294967298)"):
            with sqlite3.connect(db) as cx:cx.execute("UPDATE meta SET value="+mutation+" WHERE key='expression:tower-intent:p'")
            b=db.read_bytes();call(off,'ack',False);assert db.read_bytes()==b
            with sqlite3.connect(db) as cx:cx.execute("UPDATE meta SET value=? WHERE key='expression:tower-intent:p'",(r.J(p),))
        call(off,'preview');call(off,'ack')
        final,_,after=r.state(db)
        assert final['status']=='resolved' and after[sel]['status']=='responded' and after[other]==i[other]
        before=db.read_bytes();call(base,'replay',False);assert db.read_bytes()==before
        call(on,'replay');call(off,'replay');assert db.read_bytes()==before
        print(r.J(dict(case=c['id'],old_preview_ack_replay='rejected_no_writes',mutated_metadata=5,disabled_build_ack='resolved',enabled_disabled_replay='exact_no_writes',unrelated_actor='unchanged')))
