/* Laboratory surrounding exact production preparation and intention source.
 * Only fixture/schema setup and receipt construction are synthetic.
 * No actual sink, provider, Tower policy, or full runtime is exercised. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <openssl/sha.h>
#include "../2026-12-29-native-opinions/sqlite_abi.h"
typedef long long sqlite3_int64;
#define SQLITE_TRANSIENT ((void(*)(void*))-1)
typedef struct {char digest[65];long long tick,neural_tick;} min_receipt;
typedef struct {const char *memory,*action;} TxEpisode;
static const char *col_text(sqlite3_stmt *q,int i){return (const char *)sqlite3_column_text(q,i);}
static int eq(sqlite3_stmt *q,int i,const char *s){const char *v=col_text(q,i);return v&&s&&strcmp(v,s)==0;}
#define TEXT(i,s) (sqlite3_bind_text(q,(i),(s),-1,SQLITE_TRANSIENT)==SQLITE_OK)
#define INT(i,v) (sqlite3_bind_int64(q,(i),(v))==SQLITE_OK)
static void hex_digest(const unsigned char *s,size_t n,char out[65]){
 unsigned char d[32];size_t i;SHA256(s,n,d);for(i=0;i<32;i++)sprintf(out+i*2,"%02x",d[i]);out[64]='\0';
}
/* Unreached non-reply branch fails rather than returning invented data. */
static int co_expression_activity(sqlite3 *db,const char *epoch,long long wake,long long last,const char **report,TxEpisode *a){
 (void)db;(void)epoch;(void)wake;(void)last;(void)report;(void)a;return 0;
}
static const char *hearing_prefix="fixture not reached: ",*hearing_end=".";
static const char *expression_schema_sql="SELECT no_such_fixture_function()";
static int expression_schema(sqlite3 *db){
 /* Fixture-specific schema existence check, NOT production schema verifier. */
 sqlite3_stmt *q=NULL;int ok=sqlite3_prepare_v2(db,"SELECT delivery_key,content,content_sha256,state,before_tick,before_neural_tick,sink_id FROM emissions LIMIT 0",-1,&q,NULL)==SQLITE_OK;sqlite3_finalize(q);return ok;
}
#define EXEC(s) (sqlite3_exec(db,(s),NULL,NULL,NULL)==SQLITE_OK)
#ifdef BASELINE
#include "baseline-slice.h"
#else
#include "candidate-slice.h"
#endif
static void require(sqlite3 *db,int ok,const char *label){if(!ok){fprintf(stderr,"FAIL %s: %s\n",label,sqlite3_errmsg(db));exit(1);}}
static void receipt(sqlite3 *db,min_receipt *r){
 sqlite3_stmt *q=NULL;
 require(db,sqlite3_prepare_v2(db,"SELECT content,content_sha256,before_tick,before_neural_tick FROM emissions",-1,&q,NULL)==SQLITE_OK,"receipt query");
 require(db,sqlite3_step(q)==SQLITE_ROW,"receipt row");
 hex_digest((const unsigned char*)col_text(q,0),strlen(col_text(q,0)),r->digest);
 require(db,eq(q,1,r->digest),"computed hash matches");r->tick=sqlite3_column_int64(q,2);r->neural_tick=sqlite3_column_int64(q,3);
 require(db,sqlite3_step(q)==SQLITE_DONE,"single receipt");sqlite3_finalize(q);
}
int main(int argc,char **argv){
 sqlite3 *db=NULL;min_receipt r;int changes,ok;
 if(argc!=3)return 2;
 if(sqlite3_open(argv[2],&db)!=SQLITE_OK)return 2;
 require(db,EXEC("CREATE TEMP TABLE rt10_memory_owned(id TEXT PRIMARY KEY);INSERT INTO temp.rt10_memory_owned SELECT id FROM fixture_owned"),"owned table");
 if(!strcmp(argv[1],"prepare")){
  require(db,EXEC("BEGIN"),"begin");require(db,expression_prepare_conversation(db,"p","epoch",5,3),"actual preparation");require(db,EXEC("COMMIT"),"commit");
 }else{
  receipt(db,&r);changes=sqlite3_total_changes(db);
  if(!strcmp(argv[1],"preview")){
   require(db,co_expression_intention(db,"p","tower-conversation:p",&r,1,NULL,NULL),"actual preview");
   require(db,sqlite3_total_changes(db)==changes,"preview no writes");
   r.digest[0]=r.digest[0]=='a'?'b':'a';
   require(db,!co_expression_intention(db,"p","tower-conversation:p",&r,1,"self-m","self-e"),"wrong receipt");
   require(db,sqlite3_total_changes(db)==changes,"bad hash no writes");
  }else if(!strcmp(argv[1],"ack")){
   require(db,EXEC("BEGIN"),"ack begin");
   ok=co_expression_intention(db,"p","tower-conversation:p",&r,1,"self-m","self-e");
   require(db,ok,"actual intention ACK");require(db,EXEC("COMMIT"),"ack commit");
  }else if(!strcmp(argv[1],"replay")){
   require(db,co_expression_intention(db,"p","tower-conversation:p",&r,3,"self-m","self-e"),"actual replay");
   require(db,!co_expression_intention(db,"p","tower-conversation:p",&r,1,"self-m","self-e"),"duplicate rejected");
   require(db,sqlite3_total_changes(db)==changes,"no repeat writes");
  }else return 2;
 }
 require(db,sqlite3_close(db)==SQLITE_OK,"close");puts("OK");return 0;
}
