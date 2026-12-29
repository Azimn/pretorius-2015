#ifndef P99_STRING_SHIM
#define P99_STRING_SHIM
#include <stddef.h>
/* ABI declarations only: actual libc linkage is still required. */
void *memchr(const void *,int,size_t);
int memcmp(const void *,const void *,size_t);
int strncmp(const char *,const char *,size_t);
size_t strlen(const char *);
#endif
