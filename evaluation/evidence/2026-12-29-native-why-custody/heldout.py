import sys,sqlite3,tempfile,json
from pathlib import Path
from run import prepare,call,state,WHY,P
MUTATIONS={
 'prior_receipt_content':"UPDATE emissions SET content='changed' WHERE delivery_key LIKE 'tower-conversation:policy_%'",
 'prior_request_hash':"UPDATE minimus_native_requests SET input_sha='changed'",
 'current_text_same_shape':"UPDATE memories SET text=replace(text,'Why?','Why do you say that?') WHERE id='mh';UPDATE events SET payload_json=json_set(payload_json,'$.text',(SELECT text FROM memories WHERE id='mh')) WHERE id='h'",
 'prior_input_rewrite':"UPDATE memories SET text=replace(text,'polished instrument','perfectly obedient experiment') WHERE id='old-mh';UPDATE events SET payload_json=json_set(payload_json,'$.text',(SELECT text FROM memories WHERE id='old-mh')) WHERE id='old-h'",
 'prior_source_disowned':"DELETE FROM fixture_owned WHERE id='old-mh'",
 'current_source_disowned':"DELETE FROM fixture_owned WHERE id='mh'",
 'current_actor_change':"UPDATE events SET payload_json=json_set(payload_json,'$.actor','Rosa Brandl') WHERE id='h'",
 'new_version_alias':"UPDATE meta SET value=json_set(value,'$.lifecycle_version',4294967299) WHERE key='expression:tower-intent:p'",
 'new_intent_rewrite':"UPDATE meta SET value=json_set(value,'$.intent','greeting') WHERE key='expression:tower-intent:p'",
 'new_card_rewrite':"UPDATE meta SET value=json_set(value,'$.reply_opinion_id','500:evidence:perfectly-obedient-experiment') WHERE key='expression:tower-intent:p'",
 'old_receipt_unack':"UPDATE emissions SET state='prepared' WHERE delivery_key LIKE 'tower-conversation:policy_%'",
}
old,new,off=sys.argv[1:]
for name,sql in MUTATIONS.items():
 with tempfile.TemporaryDirectory() as td:
    tmp=Path(td);db=tmp/'db';prepare(db,tmp,old,{})
    call(new,'prepare',db);assert state(db)[1][0]==WHY
    with sqlite3.connect(db) as cx:cx.executescript(sql)
    before=db.read_bytes()
    for binary in (new,off):
      for command in ('preview','ack'):
        call(binary,command,db,success=False);assert db.read_bytes()==before
    print(json.dumps(dict(case=name,refused=4,unchanged=True)))
