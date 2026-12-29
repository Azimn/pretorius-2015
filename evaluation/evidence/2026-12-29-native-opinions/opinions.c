#include "opinions.h"
#include <string.h>
struct p99_card {const char *key,*id,*speech,*why,*challenge;short related;};
#include "bank.inc"
#define P99_COUNT (sizeof p99_cards/sizeof p99_cards[0])
static struct p99_result none(void){struct p99_result r={NULL,NULL};return r;}
static struct p99_result output(size_t i,const char *speech){
 struct p99_result r=none();if(speech){r.id=p99_cards[i].id;r.speech=speech;}return r;
}
static int compare_span(const char *s,size_t n,const char *key){
 size_t k=strlen(key),m=n<k?n:k;int c=memcmp(s,key,m);
 return c?c:n<k?-1:n>k?1:0;
}
struct p99_result p99_render(const char *id,size_t n,enum p99_act act){
 size_t lo=0,hi=P99_COUNT,i;int c;
 if(!id||!n||n>180||memchr(id,0,n)||act<P99_OPINION||act>P99_RELATED)return none();
 while(lo<hi){size_t mid=lo+(hi-lo)/2;i=p99_ids[mid];c=compare_span(id,n,p99_cards[i].id);
  if(c<0)hi=mid;else if(c>0)lo=mid+1;else{
   switch(act){
   case P99_OPINION:return output(i,p99_cards[i].speech);
   case P99_WHY:return output(i,p99_cards[i].why);
   case P99_CHALLENGE:return output(i,p99_cards[i].challenge);
   case P99_RELATED:if(p99_cards[i].related>=0){i=(size_t)p99_cards[i].related;return output(i,p99_cards[i].speech);}return none();
   default:return none();
   }
  }
 }return none();
}
static const char *const prefix[]={"what do you think of ","how do you feel about ","tell me what you think of "};
struct p99_result p99_direct(const char *text,size_t n){
 char buf[1201];size_t i,j,k,lo=0,hi=P99_COUNT;const char *key=NULL;int c;
 if(!text||!n||n>1200||memchr(text,0,n))return none();
 for(i=0;i<n;i++){
  unsigned char b=(unsigned char)text[i];
  if(b>='A'&&b<='Z')b=(unsigned char)(b+'a'-'A');
  if(!((b>='a'&&b<='z')||(b>='0'&&b<='9')||b==' '||b=='\''||b=='-'||(b=='?'&&i==n-1)))return none();
  buf[i]=(char)b;
 }
 buf[n]=0;
 for(i=0;i<sizeof prefix/sizeof prefix[0];i++){k=strlen(prefix[i]);
  if(n>k&&memcmp(buf,prefix[i],k)==0){key=buf+k;break;}
 }
 if(!key||(i<2&&buf[n-1]!='?'))return none();
 if(buf[n-1]=='?')buf[--n]=0;
 if(!strncmp(key,"a ",2))key+=2;else if(!strncmp(key,"an ",3))key+=3;else if(!strncmp(key,"the ",4))key+=4;
 /* Topic normalization (only spaces and hyphen separators allowed). */
 for(i=0,j=0;key[i];i++){char b=key[i]=='-'?' ':key[i];if(b==' '&&(!j||buf[j-1]==' '))continue;buf[j++]=b;}
 if(j&&buf[j-1]==' ')j--;
 if(!j)return none();
 buf[j]=0;
 while(lo<hi){
  size_t mid=lo+(hi-lo)/2;c=compare_span(buf,j,p99_cards[mid].key);
  if(c<0)hi=mid;else if(c>0)lo=mid+1;else return output(mid,p99_cards[mid].speech);
 }return none();
}
