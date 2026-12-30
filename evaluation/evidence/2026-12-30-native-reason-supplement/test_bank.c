#include <stdio.h>
#include <string.h>
#include "opinions.h"
struct p99_card {const char *key,*id,*speech,*why,*challenge;short related;};
#include "bank.inc"
int main(void){
 size_t i; int a;
 for(i=0;i<sizeof p99_cards/sizeof p99_cards[0];i++)for(a=0;a<4;a++){
 struct p99_result r=p99_render(p99_cards[i].id,strlen(p99_cards[i].id),(enum p99_act)a);
 printf("%s\t%d\t%s\t%s\n",p99_cards[i].id,a,r.id?r.id:"NULL",r.speech?r.speech:"NULL");
 }
 return 0;
}
