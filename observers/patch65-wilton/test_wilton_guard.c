#include <stdio.h>
#include <stdlib.h>
#include "admission.h"
static unsigned checks;
#define T(x) do { ++checks; if(!(x)){fprintf(stderr,"FAIL %d: %s\n",__LINE__,#x);exit(1);} }while(0)
int main(void){
 Sample s={.valid=1,.cb=FIELD,.cb1=FIELD1,.mapg=0,.mapn=26,.party=6,.counter=111,.x=20,.y=24,.ox=20,.oy=24,.scriptstatus=2}; Gate g={.phase=BOOT};observe(&g,&s);T(g.phase==FIELD_NAV);T(permit(&g,&s,NAV,32));T(!permit(&g,&s,NAV,1));T(!permit(&g,&s,TALK,1));T(!permit(&g,&s,SAVE_KEY,1));T(!arm_save(&g,&s));T(!resume_wild(&g,&s));
 s.counter=110;T(!permit(&g,&s,NAV,32));s.counter=111;s.trainerflag=1;T(!permit(&g,&s,NAV,32));s.trainerflag=0;s.x=5;T(!permit(&g,&s,NAV,32));s.x=42;T(!permit(&g,&s,NAV,16));s.y=3;T(!permit(&g,&s,NAV,64));s.y=25;T(!permit(&g,&s,NAV,128));
 s.x=s.ox=39;s.y=s.oy=5;s.facing=4;T(permit(&g,&s,TALK,1));accepted(&g,&s,TALK,1);T(g.talkstage==1);T(!permit(&g,&s,NAV,32));
 s.trainer=CYBIL;s.locked=1;s.scriptstatus=0;s.scriptmode=2;s.native=FIELD_WAIT;s.script=FIELD_CURSOR;s.boxmode=2;s.boxvisible=1;s.drawcount=1;s.drawstate=3;s.textmatch=1;s.introtext=CYBIL_TEXT;s.activeprinters=1;s.printervalid=1;s.printer=1;s.pstate=2;s.pprompt=0xfb;s.pchar=FIELD_TEXT+6;
 T(permit(&g,&s,TALK,1));s.textmatch=0;T(!permit(&g,&s,TALK,1));s.textmatch=1;s.trainer=567;T(!permit(&g,&s,TALK,1));s.trainer=CYBIL;s.counter=110;T(!permit(&g,&s,TALK,1));s.counter=111;s.trainerflag=1;T(!permit(&g,&s,TALK,1));s.trainerflag=0;s.pchar++;T(!permit(&g,&s,TALK,1));s.pchar--;accepted(&g,&s,TALK,1);T(g.talkstage==2);T(!permit(&g,&s,TALK,1));
 s.native=INTRO_WAIT;s.script=BUTTON_CURSOR;s.boxmode=0;s.drawcount=0;s.activeprinters=0;T(permit(&g,&s,TALK,1));accepted(&g,&s,TALK,1);T(g.talkstage==3);s.in=1;s.cb=BATTLE_MAIN;s.flags=TRAINER;s.saved=TRAINER_END;observe(&g,&s);T(g.phase==ENCOUNTER);T(g.trainer_witness);T(permit(&g,&s,WAIT,0));for(unsigned i=0;i<5;i++)for(unsigned k=1;k<1024;k++)T(!permit(&g,&s,i,k));s.trainer=567;observe(&g,&s);T(g.phase==HOLD);T(!arm_save(&g,&s));printf("PASS %u assertions (5115 nonzero combat key denials)\n",checks);return 0;
}
