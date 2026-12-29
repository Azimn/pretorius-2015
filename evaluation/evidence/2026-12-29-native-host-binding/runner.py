import sys,sqlite3,json,subprocess,tempfile,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
J=lambda x:json.dumps(x,separators=(',',':'))
UNKNOWN='I heard your question, but I cannot give you a reliable answer.'
GREETING='Good day. What brings you to the tower today?'
VERSION='pretorius-opinions500-c99-v1'
Q='What do you think of a perfectly obedient experiment?'
def setup(path,c):
    db=sqlite3.connect(path)
    db.executescript("""CREATE TABLE policy_decisions(id TEXT PRIMARY KEY,tick,trigger,selected_action,state_pressure_json);
    CREATE TABLE memories(id TEXT PRIMARY KEY,source_event_id,source,created_tick,kind,active,external,evidence_class,text,tags_json);
    CREATE TABLE events(id TEXT PRIMARY KEY,source,tick,kind,external,evidence_class,payload_json);
    CREATE TABLE meta(key TEXT PRIMARY KEY,value);CREATE TABLE thoughts(id TEXT PRIMARY KEY,tick,trigger,generated_by);
    CREATE TABLE fixture_owned(id TEXT PRIMARY KEY);
    CREATE TABLE emissions(delivery_key TEXT PRIMARY KEY,content,content_sha256,state,before_tick,before_neural_tick,sink_id);
    CREATE TABLE minimus_native_requests(id TEXT PRIMARY KEY,prior_tick,final_tick);""")
    actor=c.get('actor','Rosa Brandl')
    selected='r' if actor=='Rosa Brandl' else 'h'
    other='h' if selected=='r' else 'r'
    for name,eid in [('Rosa Brandl','r'),('Henry Frankenstein','h')]:
        mid='m'+eid; src='virtual-world:small-tower:epoch:observation:'+eid
        question=c.get('q',Q) if eid==selected else 'How do you feel about a polished instrument?'
        text='I hear '+name+' say: '+question
        digest=hashlib.sha256(question.encode()).hexdigest()
        db.execute('INSERT INTO memories VALUES(?,?,?,?,?,?,?,?,?,?)',(mid,eid,src,4,'social',1,0,'lived_runtime_memory',text,'[]'))
        db.execute('INSERT INTO events VALUES(?,?,?,?,?,?,?)',(eid,src,4,'social',0,'lived_runtime_memory',J(dict(actor=name,text=text))))
        db.execute('INSERT INTO fixture_owned VALUES(?)',(mid,))
        db.execute('INSERT INTO thoughts VALUES(?,?,?,?)',('t'+eid,4,'event','neural_policy:d'+eid))
        db.execute('INSERT INTO policy_decisions VALUES(?,?,?,?,?)',('d'+eid,4,'event','approach','{}'))
        intent=dict(actor=name,event_id=eid,memory_id=mid,source=src,tick=4,status='unresolved',intent='consider_reply',thought_id='t'+eid,policy_id='d'+eid,content_sha256=digest,question_spans=[dict(flags=1)])
        heard=dict(actor=name,event_id=eid,memory_id=mid,source=src,tick=4,status='segmented',authority='lexical_only',content_sha256=digest)
        db.execute('INSERT INTO meta VALUES(?,?)',('expression:event-intent:'+eid,J(intent)))
        db.execute('INSERT INTO meta VALUES(?,?)',('expression:heard-moves:'+mid,J(heard)))
    obs=c.get('observation','I am in my laboratory.')
    src='virtual-world:small-tower:epoch:observation:5'
    db.execute('INSERT INTO memories VALUES(?,?,?,?,?,?,?,?,?,?)',('obs','eo',src,5,'virtual_world_observation',1,0,'lived_runtime_memory',obs,'[]'))
    db.execute('INSERT INTO events VALUES(?,?,?,?,?,?,?)',('eo',src,5,'virtual_world_observation',0,'lived_runtime_memory',J(dict(text=obs))))
    db.execute('INSERT INTO fixture_owned VALUES(?)',('obs',))
    policy=dict(observation_memory_id='obs',social_context=dict(memory_id='m'+other),reply_context=dict(memory_id='m'+selected),offer_appraisals=dict(converse=dict(text='I could speak with '+actor+'.')))
    db.execute('INSERT INTO policy_decisions VALUES(?,?,?,?,?)',('p',5,'native_situated_source_choice','converse',J(policy)))
    mutations={
      'quoted':"UPDATE meta SET value=json_set(value,'$.question_spans',json('[{\"flags\":2}]')) WHERE key='expression:event-intent:r'",
      'protected':"UPDATE memories SET tags_json='[\"protected\"]' WHERE id='mr'",
      'not_owned':"DELETE FROM fixture_owned WHERE id='mr'",
      'deferred':"UPDATE meta SET value=json_set(value,'$.intent','defer') WHERE key='expression:event-intent:r'",
      'superseded':"UPDATE meta SET value=json_set(value,'$.status','superseded') WHERE key='expression:event-intent:r'",
      'wrong_offer':"UPDATE policy_decisions SET state_pressure_json=json_set(state_pressure_json,'$.offer_appraisals.converse.text','I could speak with Henry Frankenstein.') WHERE id='p'",
      'wrong_actor':"UPDATE events SET payload_json=json_set(payload_json,'$.actor','Henry Frankenstein') WHERE id='r'",
      'wrong_digest':"UPDATE meta SET value=json_set(value,'$.content_sha256','bad') WHERE key='expression:heard-moves:mr'",
      'wrong_source':"UPDATE events SET source='wrong' WHERE id='r'",
      'inject_renderer':"UPDATE policy_decisions SET state_pressure_json=json_set(state_pressure_json,'$.reply_renderer','attacker-version') WHERE id='p'",
      'no_context':"UPDATE policy_decisions SET state_pressure_json=json_remove(state_pressure_json,'$.reply_context') WHERE id='p'"}
    if c.get('mutation'):db.execute(mutations[c['mutation']])
    db.commit();db.close()
    return selected,other
def state(path):
    with sqlite3.connect(path) as db:
        p=json.loads(db.execute("SELECT value FROM meta WHERE key='expression:tower-intent:p'").fetchone()[0])
        e=db.execute('SELECT content,content_sha256,state FROM emissions').fetchone()
        intents={i:json.loads(v) for i,v in db.execute("SELECT substr(key,-1),value FROM meta WHERE key LIKE 'expression:event-intent:%'")}
    return p,e,intents
def run(bin,c,arm):
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'native.sqlite';sel,other=setup(path,c)
        def invoke(op, binary=bin):return subprocess.check_output([binary,op,str(path)],text=True).strip()
        invoke('prepare')
        p,e,i=state(path)
        expected=(c.get('expected',UNKNOWN) if arm=='on' else UNKNOWN) if c['bind'] else GREETING
        if c.get('condition'):expected='Yes, I am tired.'
        assert e[0]==expected,(c['id'],arm,e,expected)
        assert e[1]==hashlib.sha256(expected.encode()).hexdigest() and e[2]=='prepared'
        assert ('reply_candidate' in p)==c['bind']
        assert p.get('reply_renderer')==(VERSION if arm=='on' and c['bind'] else None)
        assert bool(p.get('reply_opinion_id'))==bool(arm=='on' and c.get('card'))
        assert i[other]['status']=='unresolved'
        # Only real intention validator, with a synthetic exact receipt, no external sink.
        before=path.read_bytes();invoke('preview');assert path.read_bytes()==before
        invoke('ack')
        final,em,after=state(path)
        assert after[other]==i[other]
        assert after[sel]['status']==('responded' if c['bind'] else i[sel]['status'])
        assert final['status']=='resolved'
        before=path.read_bytes();invoke('replay');assert path.read_bytes()==before
        result=dict(case=c['id'],arm=arm,prepared=p,emission=list(e),ack_intention=final,other_unchanged=True,selected_status=after[sel]['status'],cold_replay=True)
        print(J(result),flush=True);return result
if __name__=='__main__':
 for c in json.loads((D/'fixture.json').read_text()):
     rs=[run(bin,c,arm) for bin,arm in zip(sys.argv[1:],('baseline','off','on'))]
     assert {k:v for k,v in rs[0].items() if k!='arm'}=={k:v for k,v in rs[1].items() if k!='arm'},c['id']
