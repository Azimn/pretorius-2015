/* ISO C99 core. One line per turn. ASCII words shorter than 16 bytes. */
#ifndef CAP
#define CAP 128
#endif
typedef struct { char noun[16], who, sign; } Fact;
typedef struct { Fact bank[(CAP-2)/sizeof(Fact)]; unsigned short next; } State;
typedef struct { const char *name,*interest,*ask; } Role;
static const Role roles[]={{"Pretorius","anatomy","What led you to that view?"},{"Mira","sailing","Would you try something different?"}};
static char *copy(char *out,const char *in){
 while((*out++=*in++)){}
 return out-1;
}
static int same(const char *a,const char *b){
 while(*a && *a==*b){a++;b++;}
 return *a==*b;
}
static int words(char *p,char **v){
 int n=0,active=0,len=0;
 for(;*p;p++){
  if(*p>='A'&&*p<='Z') *p+=32;
  if(*p>='a'&&*p<='z'){
   if(!active){if(n==10)return 0;v[n++]=p;active=1;len=0;}
   if(++len==16)return 0;
  }else if(*p==' '||*p=='.'||*p=='?'||*p==','||*p=='!'){*p=0;active=0;}
  else return 0;
 }
 return n;
}
#define W(i,s) same(v[i],s)
static void turn(State *st,int mode,const Role *role,char *line,char *out){
 char *v[10],*p=out;
 int n=words(line,v),i=0,query=0,who=0,sign=1;
 unsigned k,limit=mode==1?1:sizeof st->bank/sizeof(Fact);
 Fact *found=0;
 if(!n)goto repair;
 if(W(0,"actually"))i++;
 if(i>=n)goto repair;
 if(W(i,"do")){query=1;i++;}
 if(i>=n||(!W(i,"i")&&!W(i,"you")))goto repair;
 who=W(i,"you");i++;
 if(who&&!query)goto repair;
 if(!query&&i+1<n&&W(i,"do")&&W(i+1,"not")){sign=2;i+=2;}
 if(i>=n)goto repair;
 if(W(i,"dislike")&&sign==1)sign=2;
 else if(!W(i,"like")&&!W(i,"enjoy"))goto repair;
 i++;
 if(i+1!=n)goto repair;
 for(k=0;k<limit;k++){
  Fact *a=st->bank+k;
  if(a->sign&&a->who==who&&same(a->noun,v[i])){found=a;break;}
 }
 if(query){
  if(!found){copy(out,"I cannot say.");return;}
  p=copy(out,found->sign==sign?"Yes. ":"No. ");
  sign=found->sign;
 }else{
  if(mode&&!found&&(mode!=2||st->next<limit)){
   found=&st->bank[st->next++];
   if(mode!=2&&st->next==limit)st->next=0;
  }
  if(found){copy(found->noun,v[i]);found->who=0;found->sign=sign;}
 }
 p=copy(p,who?"I ":"You ");
 p=copy(p,sign==1?"like ":"dislike ");
 p=copy(p,v[i]);
 p=copy(p,".");
 if(!query){
  if(mode&&mode!=4){
   Fact *a=0;
   for(k=0;k<limit;k++)if(st->bank[k].who){a=st->bank+k;break;}
   if(!a&&(mode!=2||st->next<limit)){
    a=st->bank+st->next++;
    if(mode!=2&&st->next==limit)st->next=0;
   }
   if(a){copy(a->noun,role->interest);a->who=a->sign=1;}
  }
  p=copy(p," I like ");p=copy(p,role->interest);copy(p,".");
 }
 return;
repair: copy(out,"Could you rephrase that?");
}
#ifdef BARE
static int io(int nr,int fd,char *p,int n){
#ifdef __x86_64__
 long r;long id=nr==3?0:nr==4?1:60;__asm__ volatile("syscall":"=a"(r):"a"(id),"D"(fd),"S"(p),"d"((long)n):"memory","rcx","r11");return (int)r;
#else
 int r;__asm__ volatile("int $0x80":"=a"(r):"a"(nr),"b"(fd),"c"(p),"d"(n):"memory");return r;
#endif
}
#define GET() (io(3,0,&ch,1)==1?(unsigned char)ch:-1)
#define PUT() io(4,1,out,j)
void _start(void){
 char ch;
 int m=3,c=0;
#else
#include <stdio.h>
#define GET() getchar()
#define PUT() fwrite(out,1,j,stdout)
int main(int argc,char **argv){
 int m=argc>1?argv[1][0]-'0':3,c=argc>2&&argv[2][0]=='1';
 if(argc>3){printf("%zu %zu\n",sizeof(State),sizeof(Fact));return 0;}
#endif
 static State state;
 char line[256],out[128];
 int x,n=0,j;
 while((x=GET())!=-1){
  if(x!='\n'){if(n<255)line[n++]=(char)x;continue;}
  line[n]=0;
  if(n==255)copy(out,"Input too long.");
  else turn(&state,m,roles+c,line,out);
  for(j=0;out[j];j++){}
  out[j++]='\n';PUT();n=0;
#ifndef BARE
  fflush(stdout);
#endif
 }
#ifdef BARE
 io(1,0,line,0);
#else
 return 0;
#endif
}
