from pathlib import Path
p=Path(__file__).resolve().parent
src=(p.parent/'2026-12-29-native-renderer/candidate-certified-reply.h').read_text()
def rep(a,b):
 global src
 assert src.count(a)==1, a
 src=src.replace(a,b)
rep('/* Match an owned question', '#include "opinions.h"\n/* Match an owned question')
rep('else if(eq(q,0,"text")&&eq(q,1,"pretorius-c99-v1"))*renderer=1;', 'else if(eq(q,0,"text")&&eq(q,1,"pretorius-c99-v1"))*renderer=1;\n else if(eq(q,0,"text")&&eq(q,1,P99_VERSION))*renderer=2;')
rep('if(renderer==0)return co_answers[condition];','if(renderer==0||renderer==2)return co_answers[condition];')
# Source-attributed direct opinion only; uncertain fallback still used by old condition query.
rep('static int co_reply_realize(', '''/* Direct opinion candidate from the exact owned, unresolved visitor event.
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
static int co_reply_realize(''')
rep('int ok=0,grounded=0,renderer=0;const char *text;', 'int ok=0,grounded=0,renderer=0;const char *text;struct p99_result opinion={NULL,NULL};')
rep('if(!co_reply_renderer(db,policy,&renderer)||!(text=co_reply_text(renderer,grounded)))goto done;', '''if(!co_reply_renderer(db,policy,&renderer)||!(text=co_reply_text(renderer,grounded)))goto done;
 if(renderer==2&&!grounded){if(!co_reply_owned_opinion(db,policy,&opinion))goto done;if(opinion.speech)text=opinion.speech;}''')
rep("'$.operation',NULL) WHERE key='expression:tower-intent:'", "'$.operation',NULL,'$.reply_opinion_id',?5) WHERE key='expression:tower-intent:'")
rep('!TEXT(3,grounded?"grounded_condition_reply":"uncertainty_reply")||!INT(4,grounded)||', '!TEXT(3,opinion.speech?"grounded_opinion_reply":grounded?"grounded_condition_reply":"uncertainty_reply")||!INT(4,grounded)||!TEXT(5,opinion.id?opinion.id:"")||')
# Preserve prior bytes and metadata for not opted-in: same original UPDATE SQL if no opinion.
rep("if(sqlite3_prepare_v2(db,\"UPDATE main.meta SET value=json_set(value,'$.intent'", "if(sqlite3_prepare_v2(db,\"UPDATE main.meta SET value=json_set(value,'$.intent'") if False else None
# Avoid modifying metadata on legacy path by branching SQL update and binding only if opinion.
old="if(sqlite3_prepare_v2(db,\"UPDATE main.meta SET value=json_set(value,'$.intent',?3,'$.reply_condition',?4,'$.content_sha256',?2,'$.activity_memory_id',NULL,'$.operation',NULL,'$.reply_opinion_id',?5) WHERE key='expression:tower-intent:'||?1 AND json_extract(value,'$.status')='prepared' AND json_type(value,'$.reply_candidate')='object'\",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||!TEXT(2,hash)||!TEXT(3,opinion.speech?\"grounded_opinion_reply\":grounded?\"grounded_condition_reply\":\"uncertainty_reply\")||!INT(4,grounded)||!TEXT(5,opinion.id?opinion.id:\"\")||sqlite3_step(q)!=SQLITE_DONE||sqlite3_changes(db)!=1)goto done;"
new=old.replace('db,"UPDATE','db,opinion.speech?"UPDATE').replace('=\'object\'",-1', '=\'object\'":"UPDATE main.meta SET value=json_set(value,\'$.intent\',?3,\'$.reply_condition\',?4,\'$.content_sha256\',?2,\'$.activity_memory_id\',NULL,\'$.operation\',NULL) WHERE key=\'expression:tower-intent:\'||?1 AND json_extract(value,\'$.status\')=\'prepared\' AND json_type(value,\'$.reply_candidate\')=\'object\'",-1').replace('!TEXT(5,opinion.id?opinion.id:"")','(opinion.speech&&!TEXT(5,opinion.id))')
rep(old,new)
rep('legacy_condition=0;char *incoming=NULL;const char *v,*text;', 'legacy_condition=0,is_opinion=0;char *incoming=NULL;const char *v,*text;struct p99_result opinion={NULL,NULL};')
rep("json_extract(value,'$.reply_condition') FROM", "json_extract(value,'$.reply_condition'),json_extract(value,'$.reply_opinion_id') FROM")
rep('else if(eq(q,0,"uncertainty_reply"))condition=CO_UNKNOWN;', '''else if(eq(q,0,"uncertainty_reply"))condition=CO_UNKNOWN;
 else if(eq(q,0,"grounded_opinion_reply")){
  if(sqlite3_column_type(q,2)!=SQLITE_TEXT||!(v=col_text(q,2)))goto done;
  opinion=p99_render(v,(size_t)sqlite3_column_bytes(q,2),P99_OPINION);
  if(!opinion.speech)goto done;
  is_opinion=1;
 }''')
rep('if(!co_reply_renderer(db,policy,&renderer)||(renderer!=0&&legacy_condition)||!(text=co_reply_text(renderer,condition)))goto done;', '''if(!co_reply_renderer(db,policy,&renderer)||(renderer!=0&&legacy_condition)||!(text=co_reply_text(renderer,condition)))goto done;
 if(is_opinion){if(renderer!=2)goto done;text=opinion.speech;}''')
(p/'candidate-certified-reply.h').write_text(src)
