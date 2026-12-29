#include "opinions.h"
/* Match an owned question to a current Corpus condition. Unknown or
 * unsupported questions retain the uncertainty response. */
static const char co_reply_uncertainty_text[]="I heard your question, but I cannot give you a reliable answer.";
/* Append values: prior persisted reply_condition values retain their meaning. */
enum co_condition { CO_UNKNOWN, CO_TIRED, CO_HUNGRY, CO_NOT_TIRED, CO_NOT_HUNGRY };
static const char *const co_answers[]={co_reply_uncertainty_text,"Yes, I am tired.","Yes, I am hungry.","No, I am not tired.","No, I am not hungry."};
/* Optional renderer ID must be selected by the trusted host, never a visitor.
 * Legacy records without it retain the original bytes. Version IDs are immutable.
 * This helper selects wording only after the existing grounding query. */
static const char *const co_pretorius_answers_v1[]={co_reply_uncertainty_text,
 "Yes. I find fatigue a singularly inconvenient interruption.",
 "I am, yes. A meal would not come amiss.",
 "No. Fatigue is not my difficulty.",
 "No, thank you. I am not hungry."};
static int co_reply_renderer(sqlite3 *db,const char *policy,int *renderer){
 sqlite3_stmt *q=NULL;int ok=0;
 if(sqlite3_prepare_v2(db,"SELECT json_type(value,'$.reply_renderer'),json_extract(value,'$.reply_renderer') FROM main.meta WHERE key='expression:tower-intent:'||?1",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||sqlite3_step(q)!=SQLITE_ROW)goto done;
 if(sqlite3_column_type(q,0)==SQLITE_NULL)*renderer=0;
 else if(eq(q,0,"text")&&eq(q,1,"pretorius-c99-v1"))*renderer=1;
 else if(eq(q,0,"text")&&eq(q,1,P99_VERSION))*renderer=2;
 else goto done;
 ok=sqlite3_step(q)==SQLITE_DONE;
 done:sqlite3_finalize(q);return ok;
}
static const char *co_reply_text(int renderer,int condition){
 if(condition<CO_UNKNOWN||condition>CO_NOT_HUNGRY)return NULL;
 if(renderer==0||renderer==2)return co_answers[condition];
 if(renderer==1)return co_pretorius_answers_v1[condition];
 return NULL;
}
/* Mixed quoted observations lack per-speaker spans. Keep them uncertain. */
static int co_reply_condition(sqlite3 *db,const char *policy,int *grounded){
 sqlite3_stmt *q=NULL;int ok=0;
 if(sqlite3_prepare_v2(db,
  "SELECT coalesce((SELECT CASE "
  "WHEN heard.text IN ('I hear '||json_extract(i.value,'$.actor')||' say: Are you tired?', 'I hear '||json_extract(i.value,'$.actor')||' say: Are you worn out?') "
  "AND (trim(m.text)='I feel worn out' OR instr('. '||trim(m.text)||' ','. I feel worn out. ')>0 OR instr('. '||trim(m.text)||' ','. I feel worn out and find it hard to concentrate. ')>0 OR instr('. '||trim(m.text)||' ','. I am getting tired. ')>0) AND instr('. '||trim(m.text)||' ','. I am not tired. ')=0 THEN 1 "
  "WHEN heard.text IN ('I hear '||json_extract(i.value,'$.actor')||' say: Are you tired?', 'I hear '||json_extract(i.value,'$.actor')||' say: Are you worn out?') "
  "AND NOT (trim(m.text)='I feel worn out' OR instr('. '||trim(m.text)||' ','. I feel worn out. ')>0 OR instr('. '||trim(m.text)||' ','. I feel worn out and find it hard to concentrate. ')>0 OR instr('. '||trim(m.text)||' ','. I am getting tired. ')>0) AND instr('. '||trim(m.text)||' ','. I am not tired. ')>0 THEN 3 "
  "WHEN heard.text IN ('I hear '||json_extract(i.value,'$.actor')||' say: Are you hungry?', 'I hear '||json_extract(i.value,'$.actor')||' say: Do you need food?') "
  "AND (instr('. '||trim(m.text)||' ','. I am painfully hungry. ')>0 OR instr('. '||trim(m.text)||' ','. I could do with something to eat. ')>0) AND instr('. '||trim(m.text)||' ','. I am not hungry. ')=0 THEN 2 "
  "WHEN heard.text IN ('I hear '||json_extract(i.value,'$.actor')||' say: Are you hungry?', 'I hear '||json_extract(i.value,'$.actor')||' say: Do you need food?') "
  "AND NOT (instr('. '||trim(m.text)||' ','. I am painfully hungry. ')>0 OR instr('. '||trim(m.text)||' ','. I could do with something to eat. ')>0) AND instr('. '||trim(m.text)||' ','. I am not hungry. ')>0 THEN 4 END FROM main.meta p JOIN main.meta i ON i.key='expression:event-intent:'||json_extract(p.value,'$.reply_candidate.event_id') "
  "JOIN main.memories heard ON heard.id=json_extract(p.value,'$.reply_candidate.memory_id') JOIN temp.rt10_memory_owned ho ON ho.id=heard.id "
  "JOIN main.memories m ON m.id=json_extract(p.value,'$.observation_memory_id') JOIN temp.rt10_memory_owned o ON o.id=m.id JOIN main.events e ON e.id=m.source_event_id "
  "WHERE p.key='expression:tower-intent:'||?1 AND json_array_length(i.value,'$.question_spans')=1 AND json_extract(i.value,'$.question_spans[0].flags')=1 "
  "AND json_extract(i.value,'$.event_id')=json_extract(p.value,'$.reply_candidate.event_id') "
  "AND json_extract(i.value,'$.actor')=json_extract(p.value,'$.reply_candidate.actor') "
  "AND json_extract(i.value,'$.memory_id')=heard.id AND heard.active=1 "
  "AND json_extract(i.value,'$.content_sha256')=json_extract(p.value,'$.reply_candidate.content_sha256') "
  "AND json_extract(i.value,'$.intent')='consider_reply' AND json_extract(i.value,'$.status')='unresolved' "
  "AND NOT EXISTS(SELECT 1 FROM json_each(heard.tags_json) WHERE lower(value) IN ('protected','private_only','do_not_disclose','confidential','content_withheld')) "
  "AND instr(m.text,char(34))=0 AND instr(m.text,char(8220))=0 AND instr(m.text,char(8221))=0 "
  "AND instr(m.text,char(8216))=0 AND instr(' '||m.text,' '||char(39))=0 AND instr(m.text,':'||char(39))=0 "
  "AND m.active=1 AND m.external=0 AND e.external=0 AND m.kind='virtual_world_observation' AND e.kind=m.kind "
  "AND m.evidence_class='lived_runtime_memory' AND e.evidence_class=m.evidence_class AND e.source=m.source AND e.tick=m.created_tick "
  "AND m.created_tick=json_extract(p.value,'$.prepared_tick') AND json_extract(e.payload_json,'$.text')=m.text "
  "AND NOT EXISTS(SELECT 1 FROM json_each(m.tags_json) WHERE lower(value) IN ('protected','private_only','do_not_disclose','confidential','content_withheld'))),0)",
 -1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||sqlite3_step(q)!=SQLITE_ROW)goto done;
 *grounded=sqlite3_column_int(q,0);ok=sqlite3_step(q)==SQLITE_DONE;
 done:sqlite3_finalize(q);return ok;
}
/* Direct opinion candidate from the exact owned, unresolved visitor event.
 * No corpus observation is needed for an authored value judgment. */
static int co_reply_owned_opinion(sqlite3 *db,const char *policy,struct p99_result *result){
 sqlite3_stmt *q=NULL;int ok=0,rc;const char *v;
 result->id=NULL;result->speech=NULL;
 if(sqlite3_prepare_v2(db,
 "SELECT substr(heard.text,length('I hear '||json_extract(i.value,'$.actor')||' say: ')+1) "
 "FROM main.meta p JOIN main.meta i ON i.key='expression:event-intent:'||json_extract(p.value,'$.reply_candidate.event_id') "
 "JOIN main.memories heard ON heard.id=json_extract(p.value,'$.reply_candidate.memory_id') JOIN temp.rt10_memory_owned ho ON ho.id=heard.id "
 "WHERE p.key='expression:tower-intent:'||?1 AND json_extract(p.value,'$.status')='prepared' "
 "AND json_array_length(i.value,'$.question_spans')=1 AND json_extract(i.value,'$.question_spans[0].flags')=1 "
 "AND json_extract(i.value,'$.event_id')=json_extract(p.value,'$.reply_candidate.event_id') "
 "AND json_extract(i.value,'$.actor')=json_extract(p.value,'$.reply_candidate.actor') "
 "AND json_extract(i.value,'$.memory_id')=heard.id AND heard.active=1 "
 "AND json_extract(i.value,'$.content_sha256')=json_extract(p.value,'$.reply_candidate.content_sha256') "
 "AND json_extract(i.value,'$.intent')='consider_reply' AND json_extract(i.value,'$.status')='unresolved' "
 "AND heard.source_event_id=json_extract(i.value,'$.event_id') "
 "AND instr(heard.text,'I hear '||json_extract(i.value,'$.actor')||' say: ')=1 "
 "AND NOT EXISTS(SELECT 1 FROM json_each(heard.tags_json) WHERE lower(value) IN ('protected','private_only','do_not_disclose','confidential','content_withheld'))",
 -1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy))goto done;
 rc=sqlite3_step(q);
 if(rc==SQLITE_DONE){ok=1;goto done;}
 if(rc!=SQLITE_ROW||!(v=col_text(q,0)))goto done;
 *result=p99_direct(v,(size_t)sqlite3_column_bytes(q,0));ok=sqlite3_step(q)==SQLITE_DONE;
 done:sqlite3_finalize(q);return ok;
}
static int co_reply_realize(sqlite3 *db,const char *policy,const char *key){
 sqlite3_stmt *q=NULL;char hash[65];int ok=0,grounded=0,renderer=0;const char *text;struct p99_result opinion={NULL,NULL};
 if(!co_reply_condition(db,policy,&grounded))goto done;
 if(!co_reply_renderer(db,policy,&renderer)||!(text=co_reply_text(renderer,grounded)))goto done;
 if(renderer==2&&!grounded){if(!co_reply_owned_opinion(db,policy,&opinion))goto done;if(opinion.speech)text=opinion.speech;}
 hex_digest((const unsigned char*)text,strlen(text),hash);
 if(sqlite3_prepare_v2(db,"UPDATE main.emissions SET content=?2,content_sha256=?3 WHERE delivery_key=?1 AND state='prepared'",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,key)||!TEXT(2,text)||!TEXT(3,hash)||sqlite3_step(q)!=SQLITE_DONE||sqlite3_changes(db)!=1)goto done;
 sqlite3_finalize(q);q=NULL;
 if(sqlite3_prepare_v2(db,opinion.speech?"UPDATE main.meta SET value=json_set(value,'$.intent',?3,'$.reply_condition',?4,'$.content_sha256',?2,'$.activity_memory_id',NULL,'$.operation',NULL,'$.reply_opinion_id',?5) WHERE key='expression:tower-intent:'||?1 AND json_extract(value,'$.status')='prepared' AND json_type(value,'$.reply_candidate')='object'":"UPDATE main.meta SET value=json_set(value,'$.intent',?3,'$.reply_condition',?4,'$.content_sha256',?2,'$.activity_memory_id',NULL,'$.operation',NULL) WHERE key='expression:tower-intent:'||?1 AND json_extract(value,'$.status')='prepared' AND json_type(value,'$.reply_candidate')='object'",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||!TEXT(2,hash)||!TEXT(3,opinion.speech?"grounded_opinion_reply":grounded?"grounded_condition_reply":"uncertainty_reply")||!INT(4,grounded)||(opinion.speech&&!TEXT(5,opinion.id))||sqlite3_step(q)!=SQLITE_DONE||sqlite3_changes(db)!=1)goto done;
 ok=1;
 done:sqlite3_finalize(q);return ok;
}
/* The caller owns the existing authenticated ACK transaction. An old
 * candidate on a non-reply emission is audit context only, never consumed. */
static int co_reply_intention(sqlite3 *db,const char *policy,const char *key,const min_receipt *receipt,int state,const char *memory,const char *event){
 sqlite3_stmt *q=NULL;char hash[65];int rc,ok=0,renderer=0,condition=CO_UNKNOWN,legacy_condition=0,is_opinion=0;char *incoming=NULL;const char *v,*text;struct p99_result opinion={NULL,NULL};
 if(sqlite3_prepare_v2(db,"SELECT json_extract(value,'$.intent'),json_extract(value,'$.reply_condition'),json_extract(value,'$.reply_opinion_id') FROM main.meta WHERE key='expression:tower-intent:'||?1",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||sqlite3_step(q)!=SQLITE_ROW)goto done;
 if(eq(q,0,"grounded_condition_reply")){
  if(sqlite3_column_type(q,1)==SQLITE_NULL){condition=CO_TIRED;legacy_condition=1;}
  else if(sqlite3_column_type(q,1)==SQLITE_INTEGER&&(sqlite3_column_int64(q,1)==CO_TIRED||sqlite3_column_int64(q,1)==CO_HUNGRY||sqlite3_column_int64(q,1)==CO_NOT_TIRED||sqlite3_column_int64(q,1)==CO_NOT_HUNGRY))condition=sqlite3_column_int(q,1);
  else goto done;
 }
 else if(eq(q,0,"uncertainty_reply"))condition=CO_UNKNOWN;
 else if(eq(q,0,"grounded_opinion_reply")){
  if(sqlite3_column_type(q,2)!=SQLITE_TEXT||!(v=col_text(q,2)))goto done;
  opinion=p99_render(v,(size_t)sqlite3_column_bytes(q,2),P99_OPINION);
  if(!opinion.speech)goto done;
  is_opinion=1;
 }
 else{ok=sqlite3_step(q)==SQLITE_DONE;goto done;}
 if(sqlite3_step(q)!=SQLITE_DONE)goto done;
 sqlite3_finalize(q);q=NULL;
 if(!co_reply_renderer(db,policy,&renderer)||(renderer!=0&&legacy_condition)||!(text=co_reply_text(renderer,condition)))goto done;
 if(is_opinion){if(renderer!=2)goto done;text=opinion.speech;}
 hex_digest((const unsigned char*)text,strlen(text),hash);
 if(strcmp(hash,receipt->digest)||receipt->tick>=LLONG_MAX-1||(state!=1&&state!=3)||((memory==NULL)!=(event==NULL)))goto done;
 if(sqlite3_prepare_v2(db,"SELECT i.key FROM main.meta p JOIN main.meta i ON i.key='expression:event-intent:'||json_extract(p.value,'$.reply_candidate.event_id') WHERE p.key='expression:tower-intent:'||?1 AND json_extract(i.value,'$.event_id')=json_extract(p.value,'$.reply_candidate.event_id') AND json_extract(i.value,'$.actor')=json_extract(p.value,'$.reply_candidate.actor') AND json_extract(i.value,'$.memory_id')=json_extract(p.value,'$.reply_candidate.memory_id') AND json_extract(i.value,'$.content_sha256')=json_extract(p.value,'$.reply_candidate.content_sha256') AND json_extract(i.value,'$.intent')='consider_reply' AND ((?2=1 AND json_extract(i.value,'$.status')='unresolved') OR (?2=3 AND json_extract(i.value,'$.status')='responded' AND json_extract(i.value,'$.reply_delivery_key')=?3 AND json_extract(i.value,'$.resolved_tick')=?4 AND json_extract(i.value,'$.reply_memory_id')=json_extract(p.value,'$.self_heard_memory_id') AND json_extract(i.value,'$.reply_event_id')=json_extract(p.value,'$.self_heard_event_id')))",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||!INT(2,state)||!TEXT(3,key)||!INT(4,receipt->tick+1))goto done;
 rc=sqlite3_step(q);
 if(rc!=SQLITE_ROW||!(v=col_text(q,0))||!(incoming=sqlite3_mprintf("%s",v))||sqlite3_step(q)!=SQLITE_DONE)goto done;
 sqlite3_finalize(q);q=NULL;
 if(state==1&&memory&&event){
  if(sqlite3_prepare_v2(db,"UPDATE main.meta SET value=json_set(value,'$.status','responded','$.reply_delivery_key',?2,'$.resolved_tick',?3,'$.reply_memory_id',?4,'$.reply_event_id',?5) WHERE key=?1 AND json_extract(value,'$.status')='unresolved'",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,incoming)||!TEXT(2,key)||!INT(3,receipt->tick+1)||!TEXT(4,memory)||!TEXT(5,event)||sqlite3_step(q)!=SQLITE_DONE||sqlite3_changes(db)!=1)goto done;
 }
 ok=1;
 done:sqlite3_finalize(q);sqlite3_free(incoming);return ok;
}
