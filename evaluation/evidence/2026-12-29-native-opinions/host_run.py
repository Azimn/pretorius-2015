"""Exercise actual native realization/ACK functions on fresh SQLite records."""
import sys,hashlib,sqlite3,json,subprocess,tempfile
from pathlib import Path
p=Path(__file__).resolve().parent
base,old,new=map(lambda x:str(Path(x).resolve()),sys.argv[1:4])
version='pretorius-opinions500-c99-v1'
unknown='I heard your question, but I cannot give you a reliable answer.'
rows=json.loads((p/'native_cases.json').read_text())
def run(bin,question,expected,oid,mutation='normal',renderer=version,obs='I feel worn out.',cond=0,ack=True):
    with tempfile.TemporaryDirectory() as td:
        db=Path(td)/'test.sqlite'
        cmd=[bin,str(db),question,obs,str(cond),renderer,mutation]
        raw=subprocess.run(cmd,capture_output=True,text=True,check=True).stdout.strip()
        assert raw.split(' | ')[1]==expected,(question,raw,expected)
        if mutation=='prepare':
            assert subprocess.check_output([bin,'--ack',str(db)],text=True).strip()=='COLD_ACK_OK | '+expected
        if ack:
            before=db.read_bytes()
            assert subprocess.check_output([bin,'--replay',str(db)],text=True).strip()=='COLD_REPLAY_OK'
            assert db.read_bytes()==before
        with sqlite3.connect(db) as cx:
            henry=cx.execute("SELECT value FROM meta WHERE key='expression:event-intent:hask'").fetchone()[0]
            assert json.loads(henry)==dict(actor='Henry',memory_id='hheard',event_id='hask',content_sha256='b'*64,intent='consider_reply',status='unresolved',question_spans=[dict(flags=1)])
            policy=json.loads(cx.execute("SELECT value FROM meta WHERE key='expression:tower-intent:p'").fetchone()[0])
            assert policy.get('reply_opinion_id')==oid
            text,digest=cx.execute("SELECT content,content_sha256 FROM emissions").fetchone()
            assert text==expected and digest==hashlib.sha256(text.encode()).hexdigest()
        row=dict(arm='candidate' if bin==new else 'old' if bin==old else 'base',question=question,renderer=renderer,mutation=mutation,reply=raw,opinion_id=oid,unrelated_henry='unchanged',cold_replay='byte-identical' if ack else None,policy=policy)
        print(json.dumps(row,ensure_ascii=False),flush=True)
        return policy
seen=set()
for r in rows:
    if r['kind']!='direct' or not r['id'] or r['id'] in seen:continue
    seen.add(r['id']);run(new,r['input'],r['expected'],r['id'],mutation='prepare')
    run(old,r['input'],unknown,None,renderer='legacy')
assert len(seen)==500
# Direct false positives, protected/ownership mismatch, invalid spans, altered card and version.
for r in rows:
    if r['kind']=='direct' and r['expected'] is None and '\n' not in r['input']:
        run(new,r['input'],unknown,None)
q='What do you think of a perfectly obedient experiment?'
r=next(x for x in rows if x['input']==q)
for m in ('heardprivate','notowned','source','span','actor','digest'):
    run(new,q,unknown,None,mutation=m,ack=m not in ('actor','digest'))
for m in ('cardswap','swap'):
    run(new,q,r['expected'],r['id'],mutation=m)
# Existing bodily condition and uncertainty semantics must survive, including old metadata.
old_cases=json.loads((p.parent/'2026-12-29-native-renderer'/'cases.json').read_text())
old_text={0:unknown,1:"Yes, I am tired.",2:"Yes, I am hungry.",3:"No, I am not tired.",4:"No, I am not hungry."}
v1={0:unknown,1:"Yes. I find fatigue a singularly inconvenient interruption.",2:"I am, yes. A meal would not come amiss.",3:"No. Fatigue is not my difficulty.",4:"No, thank you. I am not hungry."}
for c in old_cases.values():
    for ver,expected in [('legacy',old_text[c['condition']]),('pretorius-c99-v1',v1[c['condition']])]:
        a=run(old,c['question'],expected,None,renderer=ver,obs=c['observation'],cond=c['condition'])
        b=run(new,c['question'],expected,None,renderer=ver,obs=c['observation'],cond=c['condition'])
        assert a==b,('legacy policy changed',a,b)
    run(new,c['question'],old_text[c['condition']],None,obs=c['observation'],cond=c['condition'])
