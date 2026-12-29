#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <time.h>
#include <openssl/sha.h>
#ifdef REAL_SQLITE_HEADER
#include <sqlite3.h>
#else
#include "sqlite_abi.h"
#endif
typedef struct { const char *digest; long long tick; } min_receipt;
static const char *col_text(sqlite3_stmt *q,int i){return (const char *)sqlite3_column_text(q,i);}
static int eq(sqlite3_stmt *q,int i,const char *s){const char *v=col_text(q,i);return v&&strcmp(v,s)==0;}
#define TEXT(i,s) (sqlite3_bind_text(q,(i),(s),-1,NULL)==SQLITE_OK)
#define INT(i,v) (sqlite3_bind_int64(q,(i),(v))==SQLITE_OK)
static void hex_digest(const unsigned char *s,size_t n,char out[65]){
 unsigned char d[32]; size_t i;
 SHA256(s,n,d); for(i=0;i<32;i++)sprintf(out+i*2,"%02x",d[i]);out[64]='\0';
}
#ifdef BASELINE
#include "baseline-certified-reply.h"
#else
#include "candidate-certified-reply.h"
#endif
static sqlite3 *db;
static void require(int ok,const char *label){
 if(!ok){fprintf(stderr,"FAIL %s: %s\n",label,sqlite3_errmsg(db));exit(1);}
}
static void sql(const char *s){require(sqlite3_exec(db,s,NULL,NULL,NULL)==SQLITE_OK,s);}
static void exec_owned(char *s){require(s!=NULL,"allocate SQL");sql(s);sqlite3_free(s);}
static void select_text(const char *s,char *out,size_t cap){
 sqlite3_stmt *q=NULL;const char *v;
 require(sqlite3_prepare_v2(db,s,-1,&q,NULL)==SQLITE_OK,"select");
 require(sqlite3_step(q)==SQLITE_ROW,"select row");v=col_text(q,0);
 require(v!=NULL&&strlen(v)<cap,"select value");strcpy(out,v);
 require(sqlite3_step(q)==SQLITE_DONE,"one row");sqlite3_finalize(q);
}
static void schema(void){
 sql("CREATE TABLE meta(key PRIMARY KEY,value);"
 "CREATE TABLE memories(id,text,source_event_id,active,external,kind,evidence_class,source,created_tick,tags_json);"
 "CREATE TEMP TABLE rt10_memory_owned(id);"
 "CREATE TABLE events(id,external,kind,evidence_class,source,tick,payload_json);"
 "CREATE TABLE emissions(delivery_key PRIMARY KEY,state,content,content_sha256);"
 "INSERT INTO memories VALUES('heard','','ask',1,1,'speech','reported','Rosa',8,'[]');"
 "INSERT INTO memories VALUES('body','','obs',1,0,'virtual_world_observation','lived_runtime_memory','tower',9,'[]');"
 "INSERT INTO events SELECT source_event_id,external,kind,evidence_class,source,created_tick,json_object('text',text) FROM memories WHERE id='body';"
 "INSERT INTO rt10_memory_owned SELECT id FROM memories;"
 "INSERT INTO emissions VALUES('speech','prepared','original','original');"
 "INSERT INTO meta VALUES('expression:event-intent:ask',json_object('actor','Rosa','memory_id','heard','event_id','ask','content_sha256','aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa','intent','consider_reply','status','unresolved','question_spans',json_array(json_object('flags',1))));"
 "INSERT INTO meta VALUES('expression:event-intent:hask',json_object('actor','Henry','memory_id','hheard','event_id','hask','content_sha256','bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb','intent','consider_reply','status','unresolved','question_spans',json_array(json_object('flags',1))));"
 "INSERT INTO meta VALUES('expression:tower-intent:p',json_object('reply_candidate',json_object('actor','Rosa','memory_id','heard','event_id','ask','content_sha256','aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'),'prepared_tick',9,'observation_memory_id','body','status','prepared'));");
}
static void open_db(const char *path){require(sqlite3_open(path,&db)==SQLITE_OK,"open");}
int main(int argc,char **argv){
 char answer[256],digest[65],expected[65],state[64];int condition=0,changes,ok,should_accept;
 min_receipt receipt;
 if(argc==3&&!strcmp(argv[1],"--bench")){
  int k; clock_t start;
  open_db(":memory:");schema();
  sql("UPDATE memories SET text='I hear Rosa say: Are you tired?' WHERE id='heard';UPDATE memories SET text='I feel worn out.' WHERE id='body';UPDATE events SET payload_json=json_object('text','I feel worn out.') WHERE id='obs';");
  if(!strcmp(argv[2],"pretorius-c99-v1"))sql("UPDATE meta SET value=json_set(value,'$.reply_renderer','pretorius-c99-v1') WHERE key='expression:tower-intent:p'");
  start=clock();
  for(k=0;k<3000;k++){
   sql("SAVEPOINT bench");require(co_reply_realize(db,"p","speech"),"bench realization");sql("ROLLBACK TO bench;RELEASE bench");
  }
  printf("%.3f\n",1e6*(double)(clock()-start)/CLOCKS_PER_SEC/3000.0);
  sqlite3_close(db);return 0;
 }
 if(argc==3&&!strcmp(argv[1],"--ack")){
  open_db(argv[2]);
  select_text("SELECT content_sha256 FROM emissions",digest,sizeof digest);
  select_text("SELECT content FROM emissions",answer,sizeof answer);
  receipt.digest=digest;receipt.tick=10;
  changes=sqlite3_total_changes(db);
  receipt.digest="wrong";require(!co_reply_intention(db,"p","speech",&receipt,1,"m","e"),"cold wrong receipt refused");
  require(sqlite3_total_changes(db)==changes,"cold wrong digest no writes");
  receipt.digest=digest;
  sql("BEGIN");
  require(co_reply_intention(db,"p","speech",&receipt,1,"m","e"),"cold initial ack");
  sql("UPDATE meta SET value=json_set(value,'$.self_heard_memory_id','m','$.self_heard_event_id','e') WHERE key='expression:tower-intent:p';COMMIT");
  select_text("SELECT json_extract(value,'$.status') FROM meta WHERE key='expression:event-intent:ask'",state,sizeof state);
  require(!strcmp(state,"responded"),"cold initial ack status");
  printf("COLD_ACK_OK | %s\n",answer);sqlite3_close(db);return 0;
 }
 if(argc==3&&!strcmp(argv[1],"--replay")){
  open_db(argv[2]);
  select_text("SELECT content_sha256 FROM emissions",digest,sizeof digest);
  receipt.digest=digest;receipt.tick=10;changes=sqlite3_total_changes(db);
  require(co_reply_intention(db,"p","speech",&receipt,3,"m","e"),"separate process replay");
  require(sqlite3_total_changes(db)==changes,"separate process zero writes");
  require(!co_reply_intention(db,"p","speech",&receipt,1,"m","e"),"separate process duplicate refused");
  require(sqlite3_total_changes(db)==changes,"separate process duplicate zero writes");
  printf("COLD_REPLAY_OK\n");sqlite3_close(db);return 0;
 }
 if(argc!=7){fprintf(stderr,"usage: harness DB QUESTION OBS CONDITION RENDERER MUTATION\n");return 2;}
 open_db(argv[1]);schema();
 exec_owned(sqlite3_mprintf("UPDATE memories SET text='I hear Rosa say: '||%Q WHERE id='heard';UPDATE memories SET text=%Q WHERE id='body';UPDATE events SET payload_json=json_object('text',%Q) WHERE id='obs';",argv[2],argv[3],argv[3]));
 if(strcmp(argv[5],"legacy")){
  if(!strcmp(argv[5],"null"))sql("UPDATE meta SET value=json_set(value,'$.reply_renderer',NULL) WHERE key='expression:tower-intent:p'");
  else if(!strcmp(argv[5],"numeric"))sql("UPDATE meta SET value=json_set(value,'$.reply_renderer',1) WHERE key='expression:tower-intent:p'");
  else exec_owned(sqlite3_mprintf("UPDATE meta SET value=json_set(value,'$.reply_renderer',%Q) WHERE key='expression:tower-intent:p'",argv[5]));
 }
 if(!strcmp(argv[6],"actor"))sql("UPDATE meta SET value=json_set(value,'$.reply_candidate.actor','Henry') WHERE key='expression:tower-intent:p'");
 if(!strcmp(argv[6],"digest"))sql("UPDATE meta SET value=json_set(value,'$.reply_candidate.content_sha256','bad') WHERE key='expression:tower-intent:p'");
 if(!strcmp(argv[6],"heardprivate"))sql("UPDATE memories SET tags_json='[\"private_only\"]' WHERE id='heard'");
 if(!strcmp(argv[6],"notowned"))sql("DELETE FROM rt10_memory_owned WHERE id='heard'");
 if(!strcmp(argv[6],"source"))sql("UPDATE memories SET source_event_id='hask' WHERE id='heard'");
 if(!strcmp(argv[6],"span"))sql("UPDATE meta SET value=json_set(value,'$.question_spans',json_array(json_object('flags',2))) WHERE key='expression:event-intent:ask'");
 if(!strcmp(argv[6],"private"))sql("UPDATE memories SET tags_json='[\"private_only\"]' WHERE id='body'");
 require(co_reply_condition(db,"p",&condition)&&condition==atoi(argv[4]),"actual condition");
 changes=sqlite3_total_changes(db);
 ok=co_reply_realize(db,"p","speech");
#ifdef BASELINE
 should_accept=1;
#else
 should_accept=!strcmp(argv[5],"legacy")||!strcmp(argv[5],"pretorius-c99-v1")||!strcmp(argv[5],P99_VERSION);
#endif
 require(ok==should_accept,"renderer admission");
 if(!ok){require(sqlite3_total_changes(db)==changes,"rejected renderer no writes");printf("REJECT\n");sqlite3_close(db);return 0;}
 select_text("SELECT content FROM emissions",answer,sizeof answer);
 select_text("SELECT content_sha256 FROM emissions",digest,sizeof digest);
 hex_digest((const unsigned char*)answer,strlen(answer),expected);
 require(!strcmp(digest,expected),"exact emitted bytes");
 receipt.digest=digest;receipt.tick=10;
 if(!strcmp(argv[6],"prepare")){
  printf("CONDITION %d | %s | PREPARED\n",condition,answer);
  sqlite3_close(db);return 0;
 }
 if(!strcmp(argv[6],"actor")||!strcmp(argv[6],"digest")){
  changes=sqlite3_total_changes(db);
  require(!co_reply_intention(db,"p","speech",&receipt,1,"m","e"),"wrong binding rejected at ack");
  require(changes==sqlite3_total_changes(db),"no ack writes");
  printf("CONDITION %d | %s | ACK_REJECT\n",condition,answer);sqlite3_close(db);return 0;
 }
#ifndef BASELINE
 if(!strcmp(argv[6],"swap")){
  changes=sqlite3_total_changes(db);
  sql("SAVEPOINT swap;UPDATE meta SET value=json_remove(value,'$.reply_renderer') WHERE key='expression:tower-intent:p'");
  require(!co_reply_intention(db,"p","speech",&receipt,1,"m","e"),"wrong renderer cannot acknowledge original digest");
  require(sqlite3_total_changes(db)==changes+1,"no ack write on swapped version");
  sql("ROLLBACK TO swap;RELEASE swap");
 }
#endif
 if(!strcmp(argv[6],"cardswap")){
  sql("SAVEPOINT swap;UPDATE meta SET value=json_set(value,'$.reply_opinion_id','500:evidence:negative-results') WHERE key='expression:tower-intent:p'");
  changes=sqlite3_total_changes(db);
  require(!co_reply_intention(db,"p","speech",&receipt,1,"m","e"),"wrong card cannot acknowledge original digest");
  require(sqlite3_total_changes(db)==changes,"no ack write on swapped card");
  sql("ROLLBACK TO swap;RELEASE swap");
 }
 if(!strcmp(argv[6],"missing")){
  sql("SAVEPOINT missing;UPDATE meta SET value=json_remove(value,'$.reply_condition') WHERE key='expression:tower-intent:p'");
  changes=sqlite3_total_changes(db);
#ifdef BASELINE
  require(co_reply_intention(db,"p","speech",&receipt,1,NULL,NULL),"legacy missing condition");
#else
  if(!strcmp(argv[5],"legacy"))require(co_reply_intention(db,"p","speech",&receipt,1,NULL,NULL),"legacy missing condition");
  else require(!co_reply_intention(db,"p","speech",&receipt,1,NULL,NULL),"opt-in missing condition rejected");
#endif
  require(changes==sqlite3_total_changes(db),"missing condition control no writes");
  sql("ROLLBACK TO missing;RELEASE missing");
 }
 changes=sqlite3_total_changes(db);
 receipt.digest="wrong";require(!co_reply_intention(db,"p","speech",&receipt,1,"m","e"),"wrong receipt refused");
 require(changes==sqlite3_total_changes(db),"wrong digest no writes");receipt.digest=digest;
 sql("BEGIN");
 require(co_reply_intention(db,"p","speech",&receipt,1,"m","e"),"ack exact emitted version");
 sql("UPDATE meta SET value=json_set(value,'$.self_heard_memory_id','m','$.self_heard_event_id','e') WHERE key='expression:tower-intent:p';COMMIT");
 select_text("SELECT json_extract(value,'$.status') FROM meta WHERE key='expression:event-intent:ask'",state,sizeof state);
 require(!strcmp(state,"responded"),"ack status");
 require(sqlite3_close(db)==SQLITE_OK,"close");
 open_db(argv[1]);changes=sqlite3_total_changes(db);
 require(co_reply_intention(db,"p","speech",&receipt,3,"m","e"),"cold reopen exact ack replay");
 require(sqlite3_total_changes(db)==changes,"cold replay no writes");
 require(!co_reply_intention(db,"p","speech",&receipt,1,"m","e"),"duplicate initial ack refused");
 require(sqlite3_total_changes(db)==changes,"duplicate no writes");
 printf("CONDITION %d | %s | ACK_REOPEN_OK\n",condition,answer);
 sqlite3_close(db);return 0;
}
