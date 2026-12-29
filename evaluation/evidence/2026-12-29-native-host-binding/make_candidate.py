from pathlib import Path
import difflib
p=Path(__file__).resolve().parent
source=(p/'baseline-certified_situated.h').read_text()
old=' if(sqlite3_changes(db)==1){sqlite3_finalize(q);q=NULL;if(!co_reply_realize(db,policy,key))goto done;}'
new=''' if(sqlite3_changes(db)==1){
  sqlite3_finalize(q);q=NULL;
#ifdef MINIMUS_PRETORIUS_OPINIONS500
  /* Build-time host opt-in only. No visitor, policy payload or model can
   * set the renderer. Bind the immutable version after the exact owned
   * candidate gate, inside the existing owner transaction. */
  if(sqlite3_prepare_v2(db,"UPDATE main.meta SET value=json_set(value,'$.reply_renderer',?2,'$.lifecycle_version',2) WHERE key='expression:tower-intent:'||?1 AND json_extract(value,'$.status')='prepared' AND json_type(value,'$.reply_candidate')='object' AND json_type(value,'$.reply_renderer') IS NULL",-1,&q,NULL)!=SQLITE_OK||!TEXT(1,policy)||!TEXT(2,P99_VERSION)||sqlite3_step(q)!=SQLITE_DONE||sqlite3_changes(db)!=1)goto done;
  sqlite3_finalize(q);q=NULL;
#endif
  if(!co_reply_realize(db,policy,key))goto done;
 }'''
assert source.count(old)==1
candidate=source.replace(old,new)
# Version 2 fences old binaries that otherwise treat unknown intent as
# non-reply and resolve the outer policy without consuming the question.
old_check='if(!eq(q,0,"integer")||sqlite3_column_int(q,1)!=1||!eq(q,2,state==1?"prepared":"resolved")'
new_check='if(!eq(q,0,"integer")||!((sqlite3_column_int64(q,1)==1&&!eq(q,10,P99_VERSION))||(sqlite3_column_int64(q,1)==2&&eq(q,10,P99_VERSION)))||!eq(q,2,state==1?"prepared":"resolved")'
assert candidate.count(old_check)==1
candidate=candidate.replace(old_check,new_check)
old_select="json_extract(value,'$.resolved_tick') FROM main.meta WHERE key='expression:tower-intent:'"
new_select="json_extract(value,'$.resolved_tick'),json_extract(value,'$.reply_renderer') FROM main.meta WHERE key='expression:tower-intent:'"
assert candidate.count(old_select)==1
candidate=candidate.replace(old_select,new_select)
(p/'candidate-certified_situated.h').write_text(candidate)
(p/'trusted-binding.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True),candidate.splitlines(True),fromfile='a/research/minimus/runtime/certified_situated.h',tofile='b/research/minimus/runtime/certified_situated.h')))
for n,s in [('baseline',source),('candidate',candidate)]:
 a=s.index('#include "certified_reply.h"')
 b=s.index('/* The trusted Tower host operates',a)
 (p/(n+'-slice.h')).write_text(s[a:b])
