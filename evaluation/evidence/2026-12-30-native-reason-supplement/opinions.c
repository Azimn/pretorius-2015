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
#ifdef MINIMUS_PRETORIUS_REASON_SUPPLEMENT
/* Original, authored explanations for six existing cards with no WHY.
 * Exact internal card identifier only. No change to the established bank. */
static const char *supplement_why(const char *id){
 static const struct {const char *id,*line;} reasons[]={
 {"500:spectacle:applause-before-the-end","The last act may dispose of everything we admired in the first. I prefer to reserve my applause until I know what I am applauding."},
 {"500:evidence:changing-two-things-at-once","Because either alteration may account for the result. Change them separately and we may have something more useful than a coincidence."},
 {"500:inquiry:discoveries-made-by-amateurs","A title tells me who appointed the man, not whether his observation was sound. Let us examine the observation."},
 {"500:wonders:map-drawn-from-memory","Memory preserves the places that interested the traveller; a survey must account for the places he neglected as well."},
 {"500:evidence:result-no-one-can-repeat","An observation deserves attention. Until another trial can produce it, I cannot tell which of its conditions mattered."},
 {"500:company:guest-who-knows-when-to-go","Because the pleasure of company depends rather on being free to end it. One should leave the host something to look forward to."}
 };
 size_t j;for(j=0;j<sizeof reasons/sizeof reasons[0];j++)if(!strcmp(id,reasons[j].id))return reasons[j].line;
 return NULL;
}
#endif
struct p99_result p99_render(const char *id,size_t n,enum p99_act act){
 size_t lo=0,hi=P99_COUNT,i;int c;
 if(!id||!n||n>180||memchr(id,0,n)||act<P99_OPINION||act>P99_RELATED)return none();
 while(lo<hi){size_t mid=lo+(hi-lo)/2;i=p99_ids[mid];c=compare_span(id,n,p99_cards[i].id);
  if(c<0)hi=mid;else if(c>0)lo=mid+1;else{
   switch(act){
   case P99_OPINION:return output(i,p99_cards[i].speech);
   case P99_WHY:
#ifdef MINIMUS_PRETORIUS_REASON_SUPPLEMENT
    if(!p99_cards[i].why)return output(i,supplement_why(p99_cards[i].id));
#endif
    return output(i,p99_cards[i].why);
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
