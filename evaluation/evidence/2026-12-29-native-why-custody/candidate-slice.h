#include "certified_reply.h"
static int expression_prepare_conversation(sqlite3 *db,const char *policy,const char *epoch,sqlite3_int64 wake,sqlite3_int64 neural){
 sqlite3_stmt *q=NULL;char key[100],hash[65];int k,ok=0,exists,asked=0;
 sqlite3_int64 last_public=0;TxEpisode activity={0};const char *report=NULL;
 const char *intent="question",*text="Good day. What brings you to the tower today?";
 /* Initiate a public question on the first neutral conversational opportunity.
  * Only an owned, acknowledged copy of this exact question inhibits repetition.
  * Do not infer a reply, visitor identity, or disclose private thought. */
 if(sqlite3_prepare_v2(db,"SELECT EXISTS(SELECT 1 FROM main.sqlite_master WHERE name='emissions' AND type='table')",-1,&q,NULL)!=SQLITE_OK||sqlite3_step(q)!=SQLITE_ROW)goto done;
 exists=sqlite3_column_int(q,0);sqlite3_finalize(q);q=NULL;
 if(exists){
  if(!expression_schema(db)||sqlite3_prepare_v2(db,"SELECT coalesce(max(CASE WHEN p.content=?4 THEN 1 ELSE 0 END),0),coalesce(max(m.created_tick),0) FROM main.emissions p JOIN main.memories m ON m.source='local-emission:'||p.delivery_key JOIN temp.rt10_memory_owned o ON o.id=m.id JOIN main.events e ON e.id=m.source_event_id JOIN main.minimus_native_requests r ON r.id='tower-expression:'||substr(p.delivery_key,length('tower-conversation:')+1) WHERE p.state='acknowledged' AND p.sink_id='local-written-transcript' AND p.before_tick<?1 AND p.delivery_key LIKE 'tower-conversation:%' AND m.active=1 AND m.external=0 AND m.kind='confirmed_written_utterance' AND m.evidence_class='lived_runtime_memory' AND m.created_tick=p.before_tick+1 AND e.tick=m.created_tick AND e.source=m.source AND e.kind=m.kind AND e.external=0 AND e.evidence_class=m.evidence_class AND json_extract(e.payload_json,'$.text')=m.text AND r.prior_tick=p.before_neural_tick AND r.final_tick=p.before_neural_tick+1 AND m.text=?2||p.content||?3",-1,&q,NULL)!=SQLITE_OK||!INT(1,wake)||!TEXT(2,hearing_prefix)||!TEXT(3,hearing_end)||!TEXT(4,text)||sqlite3_step(q)!=SQLITE_ROW)goto done;
  asked=sqlite3_column_int(q,0);last_public=sqlite3_column_int64(q,1);
  if(asked){intent="greeting";text="Good day. I am glad to have another opportunity to talk.";}
  sqlite3_finalize(q);q=NULL;
 }
 /* A selected conversation can acknowledge the current authenticated
  * physical condition without disclosing private thoughts. */
 if(sqlite3_prepare_v2(db,"SELECT instr(m.text,'I feel worn out')>0,instr(m.text,'I am getting tired.')>0,instr(m.text,'I am painfully hungry.')>0,instr(m.text,'I could do with something to eat.')>0 FROM main.policy_decisions p JOIN main.memories m ON m.id=json_extract(p.state_pressure_json,'$.observation_memory_id') JOIN temp.rt10_memory_owned o ON o.id=m.id JOIN main.events e ON e.id=m.source_event_id WHERE p.id=?1 AND p.tick=?2 AND p.trigger='native_situated_source_choice' AND p.selected_action='converse' AND m.active=1 AND m.external=0 AND m.evidence_class='lived_runtime_memory' AND m.kind='virtual_world_observation' AND m.created_tick=?2 AND e.tick=?2 AND e.source=m.source AND e.external=0 AND e.kind=m.kind AND e.evidence_class=m.evidence_class AND json_extract(e.payload_json,'$.text')=m.text",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||!INT(2,wake)||sqlite3_step(q)!=SQLITE_ROW)goto done;
 /* Corpus uses these same observed conditions in native regulation.
  * Express only an authenticated present condition, never inferred hunger
  * from a dream, prior memory, visitor identity or private thought. */
 {
  int worn=sqlite3_column_int(q,0),tired=sqlite3_column_int(q,1),urgent=sqlite3_column_int(q,2),hungry=sqlite3_column_int(q,3);
  if(worn||tired||urgent||hungry)intent="condition_report";
  if(worn)text=(urgent||hungry)?"Good day. I am rather tired at present, and could do with something to eat.":"Good day. I am rather tired at present.";
  else if(tired)text=(urgent||hungry)?"Good day. I am getting rather tired, and could do with something to eat.":"Good day. I am getting rather tired.";
  else if(urgent)text="Good day. I am quite hungry at present.";
  else if(hungry)text="Good day. I could do with something to eat.";
 }
 if(sqlite3_step(q)!=SQLITE_DONE)goto done;
 sqlite3_finalize(q);q=NULL;
 if(asked&&!strcmp(intent,"greeting")&&last_public<wake){
  if(!co_expression_activity(db,epoch,wake,last_public,&report,&activity))goto done;
  if(report){intent="experience_report";text=report;}
 }
 k=snprintf(key,sizeof key,"tower-conversation:%s",policy);
 if(k<0||(size_t)k>=sizeof key||wake<0||neural<0)goto done;
 if(sqlite3_prepare_v2(db,"SELECT EXISTS(SELECT 1 FROM main.sqlite_master WHERE name='emissions' AND type='table')",-1,&q,NULL)!=SQLITE_OK||sqlite3_step(q)!=SQLITE_ROW)goto done;
 exists=sqlite3_column_int(q,0);sqlite3_finalize(q);q=NULL;
 if((!exists&&!EXEC(expression_schema_sql))||!expression_schema(db))goto done;
 hex_digest((const unsigned char*)text,strlen(text),hash);
 if(sqlite3_prepare_v2(db,"INSERT INTO main.emissions(delivery_key,content,content_sha256,state,before_tick,before_neural_tick) VALUES(?1,?2,?3,'prepared',?4,?5)",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,key)||!TEXT(2,text)||!TEXT(3,hash)||!INT(4,wake)||!INT(5,neural)||sqlite3_step(q)!=SQLITE_DONE)goto done;
 sqlite3_finalize(q);q=NULL;
 /* Persist a source-bound public intention beside the existing prepared
  * emission, in the same owner transaction. It constrains receipt delivery,
  * but does not grant independent motor or subject-admission authority. */
 if(sqlite3_prepare_v2(db,"INSERT INTO main.meta(key,value) SELECT 'expression:tower-intent:'||p.id,json_object('intent',?2,'public',json('true'),'observation_memory_id',json_extract(p.state_pressure_json,'$.observation_memory_id'),'activity_memory_id',?3,'operation',?4,'prior_public_tick',?5,'content_sha256',?6,'lifecycle_version',1,'status','prepared','delivery_key',?8,'prepared_tick',?7,'prepared_neural_tick',?9) FROM main.policy_decisions p WHERE p.id=?1 AND p.tick=?7",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||!TEXT(2,intent)||sqlite3_bind_text(q,3,report?activity.memory:NULL,-1,SQLITE_TRANSIENT)!=SQLITE_OK||sqlite3_bind_text(q,4,report?activity.action:NULL,-1,SQLITE_TRANSIENT)!=SQLITE_OK||!INT(5,last_public)||!TEXT(6,hash)||!INT(7,wake)||!TEXT(8,key)||!INT(9,neural)||sqlite3_step(q)!=SQLITE_DONE||sqlite3_changes(db)!=1)goto done;
 /* Bind only the exact owned encounter selected by the situated policy.
  * This is a reply candidate, not a delivered reply or permission to consume it. */
 sqlite3_finalize(q);q=NULL;
 /* PHASE141_REPLY_CANDIDATE_BEGIN */
 if(sqlite3_prepare_v2(db,
  "WITH eligible AS ( "
  " SELECT e.id event_id,m.id memory_id,json_extract(i.value,'$.actor') actor,json_extract(i.value,'$.content_sha256') digest "
  " FROM main.policy_decisions p "
  " JOIN main.memories m ON m.id=json_extract(p.state_pressure_json,'$.reply_context.memory_id') "
  " JOIN temp.rt10_memory_owned o ON o.id=m.id "
  " JOIN main.events e ON e.id=m.source_event_id "
  " JOIN main.meta i ON i.key='expression:event-intent:'||e.id "
  " JOIN main.meta h ON h.key='expression:heard-moves:'||m.id "
  " JOIN main.thoughts t ON t.id=json_extract(i.value,'$.thought_id') "
  " JOIN main.policy_decisions d ON d.id=json_extract(i.value,'$.policy_id') "
  " WHERE p.id=?1 AND p.tick=?2 AND p.trigger='native_situated_source_choice' AND p.selected_action='converse' "
  " AND m.active=1 AND m.external=0 AND e.external=0 AND m.kind='social' AND e.kind=m.kind "
  " AND m.evidence_class='lived_runtime_memory' AND e.evidence_class=m.evidence_class "
  " AND e.source=m.source AND e.tick=m.created_tick AND m.created_tick<?2 "
  " AND json_extract(e.payload_json,'$.text')=m.text AND json_extract(e.payload_json,'$.actor')=json_extract(i.value,'$.actor') "
  " AND json_extract(p.state_pressure_json,'$.offer_appraisals.converse.text') IN ('I could speak with '||json_extract(i.value,'$.actor')||'.','I could converse with '||json_extract(i.value,'$.actor')||'.') "
  " AND json_extract(i.value,'$.event_id')=e.id AND json_extract(i.value,'$.memory_id')=m.id "
  " AND json_extract(i.value,'$.source')=m.source AND json_extract(i.value,'$.tick')=m.created_tick "
  " AND json_extract(i.value,'$.status')='unresolved' AND json_extract(i.value,'$.intent')='consider_reply' "
  " AND t.trigger='event' AND t.tick=e.tick AND t.generated_by='neural_policy:'||d.id AND d.tick=e.tick AND d.selected_action IN ('approach','cooperate') "
  " AND json_extract(h.value,'$.event_id')=e.id AND json_extract(h.value,'$.memory_id')=m.id "
  " AND json_extract(h.value,'$.actor')=json_extract(i.value,'$.actor') AND json_extract(h.value,'$.source')=m.source "
  " AND json_extract(h.value,'$.tick')=e.tick AND json_extract(h.value,'$.status')='segmented' "
  " AND json_extract(h.value,'$.authority')='lexical_only' AND json_extract(h.value,'$.content_sha256')=json_extract(i.value,'$.content_sha256') "
  " AND EXISTS(SELECT 1 FROM json_each(i.value,'$.question_spans') j WHERE (json_extract(j.value,'$.flags') & 1)!=0) "
  " AND NOT EXISTS(SELECT 1 FROM json_each(m.tags_json) WHERE lower(value) IN ('protected','private_only','do_not_disclose','confidential','content_withheld')) "
  ") "
  "UPDATE main.meta SET value=json_set(value,'$.reply_candidate',json((SELECT json_object('event_id',event_id,'memory_id',memory_id,'actor',actor,'content_sha256',digest) FROM eligible))) "
  " WHERE key='expression:tower-intent:'||?1 AND json_extract(value,'$.status')='prepared' AND (SELECT count(*) FROM eligible)=1 "
 ,-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||!INT(2,wake)||sqlite3_step(q)!=SQLITE_DONE)goto done;
 /* PHASE141_REPLY_CANDIDATE_END */
 if(sqlite3_changes(db)==1){
  sqlite3_finalize(q);q=NULL;
#ifdef MINIMUS_PRETORIUS_OPINIONS500
  /* Build-time host opt-in only. No visitor, policy payload or model can
   * set the renderer. Bind the immutable version after the exact owned
   * candidate gate, inside the existing owner transaction. */
  if(sqlite3_prepare_v2(db,"UPDATE main.meta SET value=json_set(value,'$.reply_renderer',?2,'$.lifecycle_version',2) WHERE key='expression:tower-intent:'||?1 AND json_extract(value,'$.status')='prepared' AND json_type(value,'$.reply_candidate')='object' AND json_type(value,'$.reply_renderer') IS NULL",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||!TEXT(2,P99_VERSION)||sqlite3_step(q)!=SQLITE_DONE||sqlite3_changes(db)!=1)goto done;
  sqlite3_finalize(q);q=NULL;
#endif
  if(!co_reply_realize(db,policy,key))goto done;
 }
 ok=1;
 done:sqlite3_finalize(q);return ok;
}

/* Versioned intentions are consumed only by their own authenticated
 * emission and self-perception. Older sealed cartridges remain readable.
 * The caller owns the transaction; a failed binding must roll it back. */
static int co_expression_intention(sqlite3 *db,const char *policy,const char *key,const min_receipt *receipt,int state,const char *memory,const char *event){
 sqlite3_stmt *q=NULL;int rc,ok=0,legacy;
 if(sqlite3_prepare_v2(db,"SELECT json_type(value,'$.lifecycle_version'),json_extract(value,'$.lifecycle_version'),json_extract(value,'$.status'),json_extract(value,'$.delivery_key'),json_extract(value,'$.content_sha256'),json_extract(value,'$.prepared_tick'),json_extract(value,'$.prepared_neural_tick'),json_extract(value,'$.self_heard_memory_id'),json_extract(value,'$.self_heard_event_id'),json_extract(value,'$.resolved_tick'),json_extract(value,'$.reply_renderer'),json_extract(value,'$.intent') FROM main.meta WHERE key='expression:tower-intent:'||?1",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy))goto done;
 rc=sqlite3_step(q);
 if(rc==SQLITE_DONE){ok=state==3;goto done;} /* historical ACK only; no new delivery without intention */
 if(rc!=SQLITE_ROW)goto done;
 legacy=sqlite3_column_type(q,0)==SQLITE_NULL;
 if(legacy){ok=state==3&&sqlite3_step(q)==SQLITE_DONE;goto done;}
 if(!eq(q,0,"integer")||!((sqlite3_column_int64(q,1)==1&&!eq(q,10,P99_VERSION))||(sqlite3_column_int64(q,1)==2&&eq(q,10,P99_VERSION)&&(eq(q,11,"grounded_condition_reply")||eq(q,11,"uncertainty_reply")||eq(q,11,"grounded_opinion_reply")))||(sqlite3_column_int64(q,1)==3&&eq(q,10,P99_VERSION)&&eq(q,11,"grounded_opinion_why")))||!eq(q,2,state==1?"prepared":"resolved")||!eq(q,3,key)||!eq(q,4,receipt->digest)||sqlite3_column_type(q,5)!=SQLITE_INTEGER||sqlite3_column_int64(q,5)!=receipt->tick||sqlite3_column_type(q,6)!=SQLITE_INTEGER||sqlite3_column_int64(q,6)!=receipt->neural_tick)goto done;
 if(state==1){
  if(sqlite3_column_type(q,7)!=SQLITE_NULL||sqlite3_column_type(q,8)!=SQLITE_NULL||sqlite3_column_type(q,9)!=SQLITE_NULL)goto done;
 }else{
  if(sqlite3_column_type(q,7)!=SQLITE_TEXT||sqlite3_column_type(q,8)!=SQLITE_TEXT||sqlite3_column_type(q,9)!=SQLITE_INTEGER||receipt->tick>=LLONG_MAX-1||sqlite3_column_int64(q,9)!=receipt->tick+1||(memory&&!eq(q,7,memory))||(event&&!eq(q,8,event)))goto done;
 }
 if(sqlite3_step(q)!=SQLITE_DONE)goto done;
 sqlite3_finalize(q);q=NULL;
 if(!co_reply_intention(db,policy,key,receipt,state,memory,event))goto done;
 if(state==1&&memory&&event){
  if(receipt->tick>=LLONG_MAX-1||sqlite3_prepare_v2(db,"UPDATE main.meta SET value=json_set(value,'$.status','resolved','$.self_heard_memory_id',?2,'$.self_heard_event_id',?3,'$.resolved_tick',?4) WHERE key='expression:tower-intent:'||?1 AND json_extract(value,'$.status')='prepared'",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||!TEXT(2,memory)||!TEXT(3,event)||!INT(4,receipt->tick+1)||sqlite3_step(q)!=SQLITE_DONE||sqlite3_changes(db)!=1)goto done;
 }
 ok=1;
 done:sqlite3_finalize(q);return ok;
}

