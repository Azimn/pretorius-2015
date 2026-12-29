from pathlib import Path
from difflib import unified_diff
D=Path(__file__).resolve().parent
reply=(D/'parent-reply.h').read_text()
situated=(D/'parent-situated.h').read_text()
# Refuse stale, different-actor or unacknowledged antecedents. Require the
# directly preceding self-heard public speech, not a global last card.
helper=r'''
/* A bounded rejoinder is possible only from a delivered direct opinion
 * in the immediately previous owned social exchange. This is source custody,
 * not general semantic interpretation or authority to create a new event. */
static int co_reply_prior_why(sqlite3 *db,const char *policy,const char *expected_prior,struct p99_result *out,char prior[40]){
 sqlite3_stmt *q=NULL;int ok=0,rc;const char *epoch,*actor,*id,*prior_policy,*speech,*hash,*request_hash,*current_question,*current_hash,*old_question,*old_hash;
 char digest[65],request_digest[65];char *message=NULL,*sql=NULL;struct p99_result opinion={NULL,NULL},reason={NULL,NULL},direct={NULL,NULL};
 out->id=NULL;out->speech=NULL;prior[0]=0;
 sql=sqlite3_mprintf("%s%s%s",
 "SELECT substr(old.key,length('expression:tower-intent:')+1),json_extract(old.value,'$.reply_opinion_id'),"
 " p.content,p.content_sha256,r.input_sha,substr(he.source,length('virtual-world:small-tower:')+1,instr(substr(he.source,length('virtual-world:small-tower:')+1),':observation:')-1),json_extract(cur.value,'$.reply_candidate.actor'),he.text,json_extract(ci.value,'$.content_sha256'),om.text,json_extract(oi.value,'$.content_sha256') "
 "FROM main.meta cur JOIN main.memories he ON he.id=json_extract(cur.value,'$.reply_candidate.memory_id') "
 "JOIN temp.rt10_memory_owned ho ON ho.id=he.id JOIN main.events hee ON hee.id=he.source_event_id "
 "JOIN main.meta ci ON ci.key='expression:event-intent:'||hee.id "
 "JOIN main.meta old ON old.key LIKE 'expression:tower-intent:%' AND old.key<>cur.key "
 "JOIN main.emissions p ON p.delivery_key=json_extract(old.value,'$.delivery_key') "
 "JOIN main.memories m ON m.id=json_extract(old.value,'$.self_heard_memory_id') "
 "JOIN temp.rt10_memory_owned mo ON mo.id=m.id JOIN main.events e ON e.id=m.source_event_id "
 "JOIN main.meta oi ON oi.key='expression:event-intent:'||json_extract(old.value,'$.reply_candidate.event_id') "
 "JOIN main.memories om ON om.id=json_extract(old.value,'$.reply_candidate.memory_id') "
 "JOIN temp.rt10_memory_owned omo ON omo.id=om.id JOIN main.events oe ON oe.id=om.source_event_id "
 "JOIN main.minimus_native_requests r ON r.id='tower-expression:'||substr(old.key,length('expression:tower-intent:')+1) "
 "WHERE cur.key='expression:tower-intent:'||?1 "
 "AND he.active=1 AND he.external=0 AND he.kind='social' AND he.evidence_class='lived_runtime_memory' "
 "AND hee.source=he.source AND hee.tick=he.created_tick AND hee.kind=he.kind AND hee.external=0 AND hee.evidence_class=he.evidence_class "
 "AND json_extract(hee.payload_json,'$.text')=he.text AND json_extract(hee.payload_json,'$.actor')=json_extract(cur.value,'$.reply_candidate.actor') "
 "AND json_extract(ci.value,'$.content_sha256')=json_extract(cur.value,'$.reply_candidate.content_sha256') "
 "AND json_extract(ci.value,'$.actor')=json_extract(cur.value,'$.reply_candidate.actor') AND json_extract(ci.value,'$.event_id')=hee.id AND json_extract(ci.value,'$.memory_id')=he.id "
 "AND json_extract(ci.value,'$.source')=he.source AND json_extract(ci.value,'$.tick')=he.created_tick "
 "AND json_array_length(ci.value,'$.question_spans')=1 AND json_extract(ci.value,'$.question_spans[0].flags')=1 "
 "AND he.text IN ('I hear '||json_extract(cur.value,'$.reply_candidate.actor')||' say: Why?', 'I hear '||json_extract(cur.value,'$.reply_candidate.actor')||' say: Why do you say that?') "
 , "AND json_extract(old.value,'$.intent')='grounded_opinion_reply' AND json_extract(old.value,'$.status')='resolved' "
 "AND json_type(old.value,'$.lifecycle_version')='integer' AND json_extract(old.value,'$.lifecycle_version')=2 "
 "AND json_extract(old.value,'$.reply_renderer')=?2 AND json_extract(old.value,'$.reply_candidate.actor')=json_extract(cur.value,'$.reply_candidate.actor') "
 "AND p.state='acknowledged' AND p.sink_id='local-written-transcript' AND p.delivery_key='tower-conversation:'||substr(old.key,length('expression:tower-intent:')+1) "
 "AND json_extract(old.value,'$.prepared_tick')=p.before_tick AND json_extract(old.value,'$.prepared_neural_tick')=p.before_neural_tick "
 "AND json_extract(old.value,'$.content_sha256')=p.content_sha256 AND json_extract(old.value,'$.resolved_tick')=p.before_tick+1 "
 "AND m.created_tick=p.before_tick+1 AND m.created_tick=he.created_tick-1 AND m.active=1 AND m.external=0 "
 "AND m.source='local-emission:'||p.delivery_key AND m.kind='confirmed_written_utterance' AND m.evidence_class='lived_runtime_memory' "
 "AND m.text=?3||p.content||?4 AND e.id=json_extract(old.value,'$.self_heard_event_id') "
 "AND e.tick=m.created_tick AND e.source=m.source AND e.kind=m.kind AND e.external=0 AND e.evidence_class=m.evidence_class AND json_extract(e.payload_json,'$.text')=m.text "
 "AND r.prior_tick=p.before_neural_tick AND r.final_tick=p.before_neural_tick+1 "
 "AND json_extract(oi.value,'$.status')='responded' AND json_extract(oi.value,'$.reply_delivery_key')=p.delivery_key "
 "AND json_extract(oi.value,'$.actor')=json_extract(cur.value,'$.reply_candidate.actor') "
 "AND json_extract(oi.value,'$.event_id')=oe.id AND json_extract(oi.value,'$.memory_id')=om.id "
 "AND json_extract(oi.value,'$.content_sha256')=json_extract(old.value,'$.reply_candidate.content_sha256') "
 "AND json_extract(oi.value,'$.reply_memory_id')=m.id AND json_extract(oi.value,'$.reply_event_id')=e.id AND json_extract(oi.value,'$.resolved_tick')=m.created_tick "
 , "AND om.active=1 AND om.external=0 AND om.kind='social' AND om.evidence_class='lived_runtime_memory' "
 "AND oe.external=0 AND oe.kind=om.kind AND oe.evidence_class=om.evidence_class AND oe.source=om.source AND oe.tick=om.created_tick "
 "AND instr(om.text,'I hear '||json_extract(cur.value,'$.reply_candidate.actor')||' say: ')=1 "
 "AND json_array_length(oi.value,'$.question_spans')=1 AND json_extract(oi.value,'$.question_spans[0].flags')=1 "
 "AND json_extract(oi.value,'$.source')=om.source AND json_extract(oi.value,'$.tick')=om.created_tick "
 "AND oe.id=json_extract(old.value,'$.reply_candidate.event_id') AND json_extract(oe.payload_json,'$.actor')=json_extract(cur.value,'$.reply_candidate.actor') "
 "AND json_extract(oe.payload_json,'$.text')=om.text "
 "AND substr(he.source,1,length('virtual-world:small-tower:'))='virtual-world:small-tower:' "
 "AND substr(om.source,1,instr(om.source,':observation:')-1)=substr(he.source,1,instr(he.source,':observation:')-1) "
 "AND NOT EXISTS(SELECT 1 FROM main.memories z JOIN temp.rt10_memory_owned zo ON zo.id=z.id WHERE z.kind='social' AND z.created_tick>om.created_tick AND z.created_tick<he.created_tick) "
 "AND NOT EXISTS(SELECT 1 FROM json_each(he.tags_json) WHERE lower(value) IN ('protected','private_only','do_not_disclose','confidential','content_withheld')) "
 "AND NOT EXISTS(SELECT 1 FROM json_each(om.tags_json) WHERE lower(value) IN ('protected','private_only','do_not_disclose','confidential','content_withheld')) "
 "AND NOT EXISTS(SELECT 1 FROM json_each(m.tags_json) WHERE lower(value) IN ('protected','private_only','do_not_disclose','confidential','content_withheld')) "
 "AND NOT EXISTS(SELECT 1 FROM main.emissions z WHERE z.delivery_key<>p.delivery_key AND z.state='acknowledged' AND z.before_tick>=p.before_tick AND z.before_tick<he.created_tick) "
 "");
 if(!sql||sqlite3_prepare_v2(db,sql,-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||!TEXT(2,P99_VERSION)||!TEXT(3,hearing_prefix)||!TEXT(4,hearing_end))goto done;
 rc=sqlite3_step(q);if(rc==SQLITE_DONE){ok=1;goto done;}
 if(rc!=SQLITE_ROW)goto done;
 prior_policy=col_text(q,0);id=col_text(q,1);speech=col_text(q,2);hash=col_text(q,3);request_hash=col_text(q,4);epoch=col_text(q,5);actor=col_text(q,6);current_question=col_text(q,7);current_hash=col_text(q,8);old_question=col_text(q,9);old_hash=col_text(q,10);
 if(expected_prior&&prior_policy&&strcmp(prior_policy,expected_prior)){ok=1;goto done;}
 if(!prior_policy||strlen(prior_policy)!=39||strncmp(prior_policy,"policy_",7)||strspn(prior_policy+7,"0123456789abcdef")!=32||!id||!speech||!hash||!request_hash||!epoch||!*epoch||!actor||!current_question||!current_hash||!old_question||!old_hash)goto done;
 if(strlen(current_question)!=(size_t)sqlite3_column_bytes(q,7)||strlen(old_question)!=(size_t)sqlite3_column_bytes(q,9)){ok=1;goto done;}
 hex_digest((const unsigned char*)current_question,strlen(current_question),digest);if(strcmp(digest,current_hash)){ok=1;goto done;}
 hex_digest((const unsigned char*)old_question,strlen(old_question),digest);if(strcmp(digest,old_hash)){ok=1;goto done;}
 if(strlen(old_question)<13+strlen(actor)){ok=1;goto done;}
 direct=p99_direct(old_question+13+strlen(actor),strlen(old_question)-13-strlen(actor));if(!direct.id||strcmp(direct.id,id)){ok=1;goto done;}
 opinion=p99_render(id,strlen(id),P99_OPINION);reason=p99_render(id,strlen(id),P99_WHY);
 if(!opinion.speech||!reason.speech||strcmp(speech,opinion.speech)){ok=1;goto done;}
 hex_digest((const unsigned char*)speech,strlen(speech),digest);
 if(strcmp(digest,hash)){ok=1;goto done;}
 message=sqlite3_mprintf("MINIMUS:tower-written-sink:v1\n%s\n%s\ntower-conversation:%s\n%s\nlocal-written-transcript",epoch,prior_policy,prior_policy,digest);
 if(!message)goto done;
 hex_digest((const unsigned char*)message,strlen(message),request_digest);
 if(strcmp(request_digest,request_hash)){ok=1;goto done;}
 memcpy(prior,prior_policy,40);
 rc=sqlite3_step(q);if(rc==SQLITE_ROW){prior[0]=0;ok=1;goto done;}if(rc!=SQLITE_DONE)goto done;
 *out=reason;ok=1;
 done:sqlite3_free(message);sqlite3_free(sql);sqlite3_finalize(q);return ok;
}
'''
# hearing_prefix defined before this include in actual situated owner; fixture
# may use its own exact constants (never treated as production self-hearing).
needle='static int co_reply_realize('
assert reply.count(needle)==1
reply=reply.replace(needle,helper+needle)
reply=reply.replace('struct p99_result opinion={NULL,NULL};\n if(!co_reply_condition','struct p99_result opinion={NULL,NULL};char prior[40]={0};\n if(!co_reply_condition',1)
old='if(renderer==2&&!grounded){if(!co_reply_owned_opinion(db,policy,&opinion))goto done;if(opinion.speech)text=opinion.speech;}'
new='''if(renderer==2&&!grounded){if(!co_reply_owned_opinion(db,policy,&opinion))goto done;
#ifdef MINIMUS_PRETORIUS_WHY
 if(!opinion.speech&&!co_reply_prior_why(db,policy,NULL,&opinion,prior))goto done;
#endif
 if(opinion.speech)text=opinion.speech;}
 if(prior[0]){
  if(sqlite3_prepare_v2(db,"UPDATE main.meta SET value=json_set(value,'$.lifecycle_version',3,'$.reply_act','why','$.reply_prior_policy',?2) WHERE key='expression:tower-intent:'||?1 AND json_extract(value,'$.lifecycle_version')=2",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||!TEXT(2,prior)||sqlite3_step(q)!=SQLITE_DONE||sqlite3_changes(db)!=1)goto done;
  sqlite3_finalize(q);q=NULL;
 }'''
assert reply.count(old)==1
reply=reply.replace(old,new)
reply=reply.replace('opinion.speech?"grounded_opinion_reply":grounded?', 'prior[0]?"grounded_opinion_why":opinion.speech?"grounded_opinion_reply":grounded?',1)
reply=reply.replace('int rc,ok=0,renderer=0,condition=CO_UNKNOWN,legacy_condition=0,is_opinion=0;', 'int rc,ok=0,renderer=0,condition=CO_UNKNOWN,legacy_condition=0,is_opinion=0,is_why=0;char prior[40];char *prior_id=NULL,*card_id=NULL;',1)
reply=reply.replace("json_extract(value,'$.reply_opinion_id') FROM main.meta WHERE key='expression:tower-intent:'", "json_extract(value,'$.reply_opinion_id'),json_extract(value,'$.reply_act'),json_extract(value,'$.reply_prior_policy') FROM main.meta WHERE key='expression:tower-intent:'",1)
needle=' else{ok=sqlite3_step(q)==SQLITE_DONE;goto done;}'
new=''' else if(eq(q,0,"grounded_opinion_why")){
  if(!eq(q,3,"why")||sqlite3_column_type(q,2)!=SQLITE_TEXT||sqlite3_column_type(q,4)!=SQLITE_TEXT||!(v=col_text(q,2))||!(card_id=sqlite3_mprintf("%s",v))||!(v=col_text(q,4))||!(prior_id=sqlite3_mprintf("%s",v)))goto done;
  is_why=1;
 }
 else{ok=sqlite3_step(q)==SQLITE_DONE;goto done;}'''
assert reply.count(needle)==1
reply=reply.replace(needle,new)
reply=reply.replace('if(is_opinion){if(renderer!=2)goto done;text=opinion.speech;}', 'if(is_opinion){if(renderer!=2)goto done;text=opinion.speech;}\n if(is_why){if(renderer!=2||!co_reply_prior_why(db,policy,prior_id,&opinion,prior)||!opinion.speech||strcmp(prior,prior_id)||strcmp(opinion.id,card_id))goto done;text=opinion.speech;}',1)
reply=reply.replace('sqlite3_free(incoming);return ok;', 'sqlite3_free(incoming);sqlite3_free(prior_id);sqlite3_free(card_id);return ok;',1)
# Keep old readers fenced, prevent unknown intent masquerade/version alias.
old="json_extract(value,'$.reply_renderer') FROM main.meta WHERE key='expression:tower-intent:'"
new="json_extract(value,'$.reply_renderer'),json_extract(value,'$.intent') FROM main.meta WHERE key='expression:tower-intent:'"
assert situated.count(old)==1
situated=situated.replace(old,new)
old='(sqlite3_column_int64(q,1)==2&&eq(q,10,P99_VERSION))'
new='(sqlite3_column_int64(q,1)==2&&eq(q,10,P99_VERSION)&&(eq(q,11,"grounded_condition_reply")||eq(q,11,"uncertainty_reply")||eq(q,11,"grounded_opinion_reply")))||(sqlite3_column_int64(q,1)==3&&eq(q,10,P99_VERSION)&&eq(q,11,"grounded_opinion_why"))'
assert situated.count(old)==1
situated=situated.replace(old,new)
for n,src,cand,file in [('reply',(D/'parent-reply.h').read_text(),reply,'certified_reply.h'),('situated',(D/'parent-situated.h').read_text(),situated,'certified_situated.h')]:
 (D/('candidate-'+n+'.h')).write_text(cand)
 (D/(n+'.patch')).write_text(''.join(unified_diff(src.splitlines(True),cand.splitlines(True),fromfile='a/research/minimus/runtime/'+file,tofile='b/research/minimus/runtime/'+file)))
a=situated.index('#include "certified_reply.h"');b=situated.index('/* The trusted Tower host operates',a)
(D/'candidate-slice.h').write_text(situated[a:b])
