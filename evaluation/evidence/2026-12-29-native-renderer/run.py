import hashlib,json,subprocess,tempfile,pathlib,sqlite3
here=pathlib.Path(__file__).resolve().parent
fixtures=json.loads((here/'cases.json').read_text())
rows=[]
def run(mode,name,test,renderer,mutation):
    with tempfile.TemporaryDirectory() as td:
        db=pathlib.Path(td)/'test.sqlite'
        cmd=[str(here/mode),str(db),test['question'],test['observation'],str(test['condition']),renderer,mutation]
        r=subprocess.run(cmd,capture_output=True,text=True,check=True)
        row=dict(mode=mode,case=name,renderer=renderer,mutation=mutation,reply=r.stdout.strip())
        if row['reply'].endswith('PREPARED'):
            q=subprocess.run([str(here/mode),'--ack',str(db)],capture_output=True,text=True,check=True)
            assert q.stdout.strip()=='COLD_ACK_OK | '+row['reply'].split(' | ')[1]
            row['cold_ack']=q.stdout.strip()
        if row['reply'].endswith(('ACK_REOPEN_OK','PREPARED')):
            before=hashlib.sha256(db.read_bytes()).hexdigest()
            q=subprocess.run([str(here/mode),'--replay',str(db)],capture_output=True,text=True,check=True)
            assert q.stdout.strip()=='COLD_REPLAY_OK'
            assert hashlib.sha256(db.read_bytes()).hexdigest()==before
            row['cold_replay']='byte-identical'
        with sqlite3.connect(db) as con:
            henry=con.execute("SELECT value FROM meta WHERE key='expression:event-intent:hask'").fetchone()[0]
            expected=json.dumps(dict(actor='Henry',memory_id='hheard',event_id='hask',content_sha256='b'*64,intent='consider_reply',status='unresolved',question_spans=[dict(flags=1)]),separators=(',',':'))
            assert henry==expected
            row['unrelated_henry']='unchanged'
        rows.append(row);return row
for name,test in fixtures.items():
    a=run('base',name,test,'legacy','normal')
    b=run('candidate',name,test,'legacy','normal')
    c=run('candidate',name,test,'pretorius-c99-v1','normal')
    assert a['reply']==b['reply']
    assert (a['reply']!=c['reply'])==(test['condition']!=0)
for kind in ('actor','digest','private'):
    test=dict(fixtures['tired'],condition=0)
    a=run('base',kind,test,'legacy',kind)
    b=run('candidate',kind,test,'legacy',kind)
    c=run('candidate',kind,test,'pretorius-c99-v1',kind)
    assert a['reply']==b['reply']==c['reply']
for kind in ('unknown-v7','numeric','null'):
    a=run('base','unsupported',fixtures['tired'],kind,'normal')
    b=run('candidate','unsupported',fixtures['tired'],kind,'normal')
    assert a['reply'].endswith('ACK_REOPEN_OK') and b['reply']=='REJECT'
for name,test in fixtures.items():
    if test['condition']:
        run('candidate',name,test,'pretorius-c99-v1','swap')
for name,test in fixtures.items():
    a=run('base',name,test,'legacy','prepare')
    b=run('candidate',name,test,'legacy','prepare')
    c=run('candidate',name,test,'pretorius-c99-v1','prepare')
    assert a['reply']==b['reply']
    assert (a['reply']!=c['reply'])==(test['condition']!=0)
run('base','legacy_implicit_condition',fixtures['tired'],'legacy','missing')
run('candidate','legacy_implicit_condition',fixtures['tired'],'legacy','missing')
run('candidate','optin_missing_condition',fixtures['tired'],'pretorius-c99-v1','missing')
for row in rows:print(json.dumps(row))
