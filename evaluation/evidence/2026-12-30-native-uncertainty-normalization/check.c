#include <stdio.h>
#include <string.h>
#include <stddef.h>
static int co_uncertain_account(const char *s){
 const char *tail=NULL;
 if(!strncmp(s,"I cannot ",9))tail=s+9;
 else if(!strncmp(s,"I could not ",12))tail=s+12;
 if(tail&&(!strcmp(tail,"say.")||!strcmp(tail,"tell.")))return 1;
 if(!strncmp(s,"I do not ",9))tail=s+9;
 else if(!strncmp(s,"I don't ",8))tail=s+8;
 else tail=NULL;
 if(tail&&!strcmp(tail,"know."))return 1;
 if(!strncmp(s,"I am not ",9))tail=s+9;
 else if(!strncmp(s,"I'm not ",8))tail=s+8;
 else tail=NULL;
 return tail&&(!strcmp(tail,"sure.")||!strcmp(tail,"certain."));
}
static int normalized_uncertainty(const char *s){
 char canonical[32];
 size_t n=strlen(s),i;
 while(n && (s[n-1]==' ' || s[n-1]=='\t' || s[n-1]=='\r' || s[n-1]=='\n')) --n;
 if(!n || n>=sizeof canonical-1) return 0;
 for(i=0;i<n;i++){
  unsigned char c=(unsigned char)s[i];
  canonical[i]=(char)((c>='a'&&c<='z'&&i==0)? c-'a'+'A': (c>='A'&&c<='Z'&&i!=0)? c-'A'+'a':c);
 }
 if(canonical[n-1]!='.') canonical[n++]='.';
 canonical[n]='\0';
 return co_uncertain_account(canonical);
}
int main(int argc,char **argv){
 if(argc!=2)return 2;
 printf("%d %d\n",co_uncertain_account(argv[1]),normalized_uncertainty(argv[1]));
 return 0;
}
