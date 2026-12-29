/* Local lab ABI declarations for system SQLite 3 only; not an SDK substitute.
 * Production builds must use their normal sqlite3.h. */
typedef struct sqlite3 sqlite3;
typedef struct sqlite3_stmt sqlite3_stmt;
#define SQLITE_OK 0
#define SQLITE_INTEGER 1
#define SQLITE_NULL 5
#define SQLITE_ROW 100
#define SQLITE_DONE 101
extern int sqlite3_open(const char *,sqlite3 **);
extern int sqlite3_close(sqlite3 *);
extern int sqlite3_exec(sqlite3 *,const char *,int (*)(void*,int,char**,char**),void *,char **);
extern int sqlite3_prepare_v2(sqlite3 *,const char *,int,sqlite3_stmt **,const char **);
extern int sqlite3_bind_text(sqlite3_stmt *,int,const char *,int,void (*)(void*));
extern int sqlite3_bind_int64(sqlite3_stmt *,int,long long);
extern int sqlite3_step(sqlite3_stmt *);
extern int sqlite3_finalize(sqlite3_stmt *);
extern int sqlite3_column_int(sqlite3_stmt *,int);
extern long long sqlite3_column_int64(sqlite3_stmt *,int);
extern int sqlite3_column_type(sqlite3_stmt *,int);
extern const unsigned char *sqlite3_column_text(sqlite3_stmt *,int);
extern int sqlite3_changes(sqlite3 *);
extern int sqlite3_total_changes(sqlite3 *);
extern char *sqlite3_mprintf(const char *,...);
extern void sqlite3_free(void *);
extern const char *sqlite3_errmsg(sqlite3 *);

#define SQLITE_TEXT 3

int sqlite3_column_bytes(sqlite3_stmt*,int);
