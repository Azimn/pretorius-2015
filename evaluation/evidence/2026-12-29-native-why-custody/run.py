import sys,sqlite3,subprocess,tempfile,json,hashlib,ctypes,os
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'2026-12-29-native-host-binding'))
import runner as r
P='policy_'+'a'*32
KEY='tower-conversation:'+P
SOURCE='local-emission:'+KEY
OLD='I admire a handsome instrument. I will admire it considerably more when it tells me the truth.'
WHY='Polishing belongs to the case. I had hoped your confidence belonged to the instrument inside it.'
UNKNOWN=r.UNKNOWN
DIRECT='An experiment that always agrees with me has become either very fortunate or very badly brought up.'
H=lambda s:hashlib.sha256(s.encode()).hexdigest()
def call(binary,op,db,policy='p',success=True):
    p=subprocess.run([binary,op,str(db),policy],text=True,capture_output=True)
    assert (p.returncode==0)==success,(op,policy,p.stderr)
class Move(ctypes.Structure):
    _fields_=[('offset',ctypes.c_size_t),('length',ctypes.c_size_t),('flags',ctypes.c_uint)]
def align_source(db):
    # Pinned actual production segmenter and exact wrapped text digest.
    lib=ctypes.CDLL(os.environ['MD_LIB'])
    lib.md_segment.argtypes=[ctypes.c_char_p,ctypes.c_size_t,ctypes.POINTER(Move)]
    lib.md_segment.restype=ctypes.c_int
    with sqlite3.connect(db) as cx:
        for mid,eid,text in cx.execute("SELECT id,source_event_id,text FROM memories WHERE kind='social'").fetchall():
            raw=text.encode();a=(Move*16)()
            count=lib.md_segment(raw,len(raw),a);assert count>0
            spans=[dict(offset=x.offset,length=x.length,flags=x.flags) for x in a[:count]]
            questions=[x for x in spans if x['flags']&1]
            for key in ('expression:event-intent:'+eid,'expression:heard-moves:'+mid):
                o=json.loads(cx.execute('SELECT value FROM meta WHERE key=?',(key,)).fetchone()[0])
                o['content_sha256']=H(text)
                o['question_spans' if 'event-intent' in key else 'spans']=questions if 'event-intent' in key else spans
                cx.execute('UPDATE meta SET value=? WHERE key=?',(r.J(o),key))
def prepare(db,tmp,old,c):
    # Actually run the parent preparation and ACK for the old opinion.
    # The surrounding event, self-hearing and signed request row are synthetic
    # fixtures, not a full authenticated Tower execution.
    r.setup(db,dict(actor='Henry Frankenstein',q=c.get('prior_q','How do you feel about a polished instrument?')))
    align_source(db)
    with sqlite3.connect(db) as cx:
        cx.executescript("""
          ALTER TABLE minimus_native_requests ADD COLUMN input_sha;
          UPDATE policy_decisions SET tick=tick-3;
          UPDATE memories SET created_tick=created_tick-3;
          UPDATE events SET tick=tick-3;
          UPDATE thoughts SET tick=tick-3;
          UPDATE meta SET value=json_set(value,'$.tick',json_extract(value,'$.tick')-3);
        """)
        # Rename the prior policy (valid production-shaped ID).
        cx.execute("UPDATE policy_decisions SET id=? WHERE id='p'",(P,))
    call(old,'prepare',db,P);call(old,'ack',db,P)
    with sqlite3.connect(db) as cx:
        speech,dig=cx.execute('SELECT content,content_sha256 FROM emissions').fetchone()
        assert H(speech)==dig
        cx.execute("UPDATE emissions SET state='acknowledged',sink_id='local-written-transcript'")
        text='I see my words appear in the conversation: “'+speech+'”'
        cx.execute('INSERT INTO memories VALUES(?,?,?,?,?,?,?,?,?,?)',('self-m','self-e',SOURCE,3,'confirmed_written_utterance',1,0,'lived_runtime_memory',text,'[]'))
        cx.execute('INSERT INTO events VALUES(?,?,?,?,?,?,?)',('self-e',SOURCE,3,'confirmed_written_utterance',0,'lived_runtime_memory',r.J(dict(text=text))))
        cx.execute("INSERT INTO fixture_owned VALUES('self-m')")
        request=H(f'MINIMUS:tower-written-sink:v1\nepoch\n{P}\n{KEY}\n{dig}\nlocal-written-transcript')
        cx.execute('INSERT INTO minimus_native_requests VALUES(?,?,?,?)',('tower-expression:'+P,0,1,request))
        # Rename prior social/observation IDs to avoid collisions with the new visit.
        # Rewrite only fixture source IDs in the referenced JSON.
        for name in ('r','h','eo'):
            cx.execute("UPDATE events SET id=? WHERE id=?",('old-'+name,name))
            cx.execute("UPDATE memories SET source_event_id=? WHERE source_event_id=?",('old-'+name,name))
        for name in ('mr','mh','obs'):
            cx.execute("UPDATE memories SET id=? WHERE id=?",('old-'+name,name))
            cx.execute("UPDATE fixture_owned SET id=? WHERE id=?",('old-'+name,name))
        cx.executescript("UPDATE meta SET key=replace(key,'expression:event-intent:','expression:event-intent:old-') WHERE key LIKE 'expression:event-intent:%'; UPDATE meta SET key=replace(key,'expression:heard-moves:','expression:heard-moves:old-') WHERE key LIKE 'expression:heard-moves:%';")
        for k,v in cx.execute("SELECT key,value FROM meta").fetchall():
            o=json.loads(v)
            for field in ('event_id','memory_id','observation_memory_id'):
                if o.get(field) in ('r','h','eo','mr','mh','obs'):o[field]='old-'+o[field]
            if 'reply_candidate' in o:
                for field in ('event_id','memory_id'):o['reply_candidate'][field]='old-'+o['reply_candidate'][field]
            cx.execute('UPDATE meta SET value=? WHERE key=?',(r.J(o),k))
        cx.execute("UPDATE thoughts SET id='old-'||id")
        cx.execute("UPDATE policy_decisions SET id='old-'||id WHERE id<>?",(P,))
    current=tmp/'current';r.setup(current,dict(actor=c.get('actor','Henry Frankenstein'),q=c.get('q','Why?')));align_source(current)
    with sqlite3.connect(db) as cx:
        cx.execute("ATTACH DATABASE ? AS new",(str(current),))
        for table in ('policy_decisions','memories','events','meta','thoughts','fixture_owned'):
            cx.execute('INSERT INTO main.'+table+' SELECT * FROM new.'+table)
        if c.get('mutation'):cx.executescript(c['mutation'])
    return speech
def state(db):
    with sqlite3.connect(db) as cx:
        p=json.loads(cx.execute("SELECT value FROM meta WHERE key='expression:tower-intent:p'").fetchone()[0])
        e=cx.execute("SELECT content,content_sha256,state FROM emissions WHERE delivery_key='tower-conversation:p'").fetchone()
        i={k:json.loads(v) for k,v in cx.execute("SELECT key,value FROM meta WHERE key LIKE 'expression:event-intent:%'")}
        return p,e,i
def run(old,new,off,c):
    rows=[]
    for binary,arm in ((old,'parent'),(new,'candidate'),(off,'off')):
        with tempfile.TemporaryDirectory() as td:
            tmp=Path(td);db=tmp/'case.sqlite'
            speech=prepare(db,tmp,old,c)
            call(binary,'prepare',db);p,e,i=state(db)
            wanted=DIRECT if c.get('direct') else WHY if c.get('expect') and arm=='candidate' else UNKNOWN
            assert e[0]==wanted,(c['id'],arm,e,p)
            assert e[1]==H(wanted)
            assert p['lifecycle_version']==(3 if wanted==WHY else 2)
            before=db.read_bytes();call(binary,'preview',db);assert db.read_bytes()==before
            if wanted==WHY:
                for op in ('preview','ack'):
                    call(old,op,db,success=False);assert db.read_bytes()==before
                with sqlite3.connect(db) as cx:cx.execute("UPDATE meta SET value=json_set(value,'$.reply_prior_policy','policy_wrong') WHERE key='expression:tower-intent:p'")
                before=db.read_bytes();call(binary,'ack',db,success=False);assert db.read_bytes()==before
                with sqlite3.connect(db) as cx:cx.execute("UPDATE meta SET value=? WHERE key='expression:tower-intent:p'",(r.J(p),))
                # Disabled new reader can finish v3; old reader cannot.
                call(off,'ack',db)
            else:call(binary,'ack',db)
            final,_,after=state(db)
            sel='r' if c.get('actor')=='Rosa Brandl' else 'h'
            assert after['expression:event-intent:'+sel]['status']=='responded'
            assert all(v==after[k] for k,v in i.items() if k!='expression:event-intent:'+sel)
            before=db.read_bytes();call(binary,'replay',db);assert db.read_bytes()==before
            if wanted==WHY:
                call(old,'replay',db,success=False);call(off,'replay',db);assert db.read_bytes()==before
            rows.append(dict(case=c['id'],arm=arm,prior_speech=speech,reply=e[0],intent=p,final=final,other_actor_and_prior_unchanged=True,cold_replay=True))
    for row in rows:print(r.J(row),flush=True)
if __name__=='__main__':
    for c in json.loads((D/'fixture.json').read_text()):run(*sys.argv[1:],c)
