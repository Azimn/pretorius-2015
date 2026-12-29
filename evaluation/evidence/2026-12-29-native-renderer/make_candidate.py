from pathlib import Path
src=Path('baseline-certified-reply.h').read_text()
needle='/* Mixed quoted observations lack per-speaker spans. Keep them uncertain. */'
insert='''/* Optional renderer ID must be selected by the trusted host, never a visitor.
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
 else goto done;
 ok=sqlite3_step(q)==SQLITE_DONE;
 done:sqlite3_finalize(q);return ok;
}
static const char *co_reply_text(int renderer,int condition){
 if(condition<CO_UNKNOWN||condition>CO_NOT_HUNGRY)return NULL;
 if(renderer==0)return co_answers[condition];
 if(renderer==1)return co_pretorius_answers_v1[condition];
 return NULL;
}
'''
assert src.count(needle)==1
src=src.replace(needle,insert+needle)
old='sqlite3_stmt *q=NULL;char hash[65];int ok=0,grounded=0;const char *text;'
assert src.count(old)==1
src=src.replace(old,old.replace('grounded=0','grounded=0,renderer=0'))
old='if(grounded<CO_UNKNOWN||grounded>CO_NOT_HUNGRY)goto done;\n text=co_answers[grounded];'
assert src.count(old)==1
src=src.replace(old,'if(!co_reply_renderer(db,policy,&renderer)||!(text=co_reply_text(renderer,grounded)))goto done;')
old='sqlite3_stmt *q=NULL;char hash[65];int rc,ok=0;char *incoming=NULL;const char *v,*text;'
assert src.count(old)==1
src=src.replace(old,old.replace('rc,ok=0','rc,ok=0,renderer=0,condition=CO_UNKNOWN,legacy_condition=0'))
src=src.replace('if(sqlite3_column_type(q,1)==SQLITE_NULL)text=co_answers[CO_TIRED];','if(sqlite3_column_type(q,1)==SQLITE_NULL){condition=CO_TIRED;legacy_condition=1;}').replace('text=co_answers[sqlite3_column_int(q,1)];','condition=sqlite3_column_int(q,1);').replace('else if(eq(q,0,"uncertainty_reply"))text=co_reply_uncertainty_text;','else if(eq(q,0,"uncertainty_reply"))condition=CO_UNKNOWN;')
old='sqlite3_finalize(q);q=NULL;\n hex_digest((const unsigned char*)text,strlen(text),hash);'
assert src.count(old)==1
src=src.replace(old,'sqlite3_finalize(q);q=NULL;\n if(!co_reply_renderer(db,policy,&renderer)||(renderer!=0&&legacy_condition)||!(text=co_reply_text(renderer,condition)))goto done;\n hex_digest((const unsigned char*)text,strlen(text),hash);')
Path('candidate-certified-reply.h').write_text(src)
