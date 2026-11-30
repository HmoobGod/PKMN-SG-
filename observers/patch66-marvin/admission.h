#ifndef SG_ADMISSION_H
#define SG_ADMISSION_H
#include <stdint.h>
#include <stdbool.h>
/* Exact Patch26 linked Thumb addresses; no guest writes. */
#define FIELD 0x081d8061u
#define FIELD1 0x081d55c9u
#define INIT_BATTLE 0x080922bdu
#define BATTLE_MAIN 0x0808f8d1u
#define WILD_END 0x080c555du
#define TRAINER_END 0x080c57b1u
#define INTRO_WAIT 0x0824e395u
#define INTRO_SCRIPT 0x083370cdu
#define INTRO_END 0x083370e5u
#define FIELD_WAIT 0x0816e4cdu
#define FIELD_CURSOR 0x083370d1u
#define BUTTON_CURSOR 0x083370d2u
#define CYBIL_TEXT 0x083a18a6u
#define FIELD_TEXT 0x0203d584u
#define FIELD_PROMPT_NEXT (FIELD_TEXT+17u)
#define FIELD_TEXT_END (FIELD_TEXT+82u)
#define TALK_PROGRESS_LIMIT 30u
#define MENU_INPUT 0x082671d1u
#define SAVE_CALLBACK 0x08266dbdu
#define SAVE_CONFIRM 0x08267015u
#define SAVE_SUCCESS 0x08266f29u
#define SAVE_ACTION 5u
#define WILD 4u
#define TRAINER 13u
#define CYBIL 742u
#define STABLE 30u
/* A boot action is never admitted after field entry. Commands are separate
 * domains, not arbitrary key injection. */
enum phase { BOOT, FIELD_NAV, ENCOUNTER, WILD_RETURN, TRAINER_RETURN, SAVE_READY, SAVING, DONE, HOLD };
enum intent { WAIT, BOOT_KEY, NAV, TALK, SAVE_KEY };
typedef struct {uint32_t cb,cb1,saved,flags,counter,script,native,menu,savecb; unsigned in,transition,locked,fading,valid,mapg,mapn,party,trainer,trainerflag,outcome,scriptstatus,scriptmode,cursor,numactions,action,yescursor,starttask; int x,y,ox,oy,facing; unsigned boxmode,boxvisible,drawcount,drawstate,slide,choice,keys,disabled,autoscroll,textmatch,activeprinters,printervalid,pstate,pprompt; uint32_t introtext,printer,pchar; } Sample;
typedef struct {enum phase phase; unsigned boot,stable,kind,seen_in,seen_end,wild_count; bool trainer_witness,save_opened,save_selected,save_confirmed; int ex,ey; unsigned talkstage,talkpending,talkage,talkbytecode; uint32_t talkprinter,talkchar;} Gate;
/* Marvin counter115: exact position and introduction. No combat keys. */
static inline bool field(const Sample*s){return s->valid&&s->cb==FIELD&&s->cb1==FIELD1&&!s->in&&!s->transition&&!s->fading&&s->mapg==0&&s->mapn==25&&s->party==6;}
static inline bool settled(const Sample*s){return s->x==s->ox&&s->y==s->oy;}
static inline bool freefield(const Sample*s){return field(s)&&!s->locked&&s->scriptstatus==2&&!s->starttask;}
static inline bool at_trainer(const Sample*s){return s->x==8&&s->y==15;}
static inline bool exact_field(const Sample*s){return field(s)&&at_trainer(s)&&s->counter==115&&!s->trainerflag;}
static inline bool speech_identity(const Sample*s){return exact_field(s)&&settled(s)&&s->locked&&s->trainer==CYBIL&&s->scriptstatus==0&&!s->starttask&&!s->choice&&!s->menu&&!s->savecb&&s->introtext==CYBIL_TEXT&&s->textmatch&&!s->disabled&&!s->autoscroll;}
static inline bool speech_owner(const Sample*s){return speech_identity(s)&&s->scriptmode==2;}
static inline bool speech_prompt(const Sample*s){return speech_owner(s)&&s->native==FIELD_WAIT&&s->script==FIELD_CURSOR&&s->boxmode==2&&s->boxvisible==1&&s->drawcount==1&&s->drawstate==3&&!s->slide&&s->activeprinters==1&&s->printervalid&&s->printer&&s->pstate==2&&(s->pchar==FIELD_TEXT+16||s->pchar==FIELD_TEXT+47)&&s->pprompt==0xfb;}
static inline bool speech_final(const Sample*s){return speech_owner(s)&&s->native==INTRO_WAIT&&s->script==BUTTON_CURSOR&&s->boxmode==0&&s->boxvisible==1&&!s->drawcount&&!s->activeprinters;}
static inline bool speech_final_identity(const Sample*s){return speech_final(s);}
static inline bool speech_final_bytecode(const Sample*s){return speech_identity(s)&&s->scriptmode==1&&s->native==INTRO_WAIT&&s->script==BUTTON_CURSOR;}
static inline unsigned route_key(const Sample*s){return 0;}
static inline void observe(Gate*g,const Sample*s){
 if(g->phase==HOLD||g->phase==DONE)return;
 if(g->phase==BOOT){if(field(s)){if(!exact_field(s)||s->x!=8||s->y!=15){g->phase=HOLD;return;}g->phase=FIELD_NAV;}else if(s->in||s->transition)g->phase=HOLD;return;}
 if(g->phase==FIELD_NAV){if(s->in||s->transition||s->cb==INIT_BATTLE){if(g->talkstage!=4||s->trainer!=CYBIL||!at_trainer(s)){g->phase=HOLD;return;}g->phase=ENCOUNTER;}else {if(!exact_field(s)||(s->locked&&s->trainer&&s->trainer!=CYBIL))g->phase=HOLD;return;}}
 if(g->phase==ENCOUNTER){if(s->in){g->seen_in=1;if(s->cb==BATTLE_MAIN){if(s->flags!=TRAINER||s->trainer!=CYBIL||!at_trainer(s)||s->saved!=TRAINER_END){g->phase=HOLD;return;}g->kind=TRAINER;g->trainer_witness=true;}}else if(g->seen_in){g->phase=(g->trainer_witness&&s->outcome==1)?TRAINER_RETURN:HOLD;}return;}if(g->phase==TRAINER_RETURN){if(s->in||s->transition||s->counter!=115){g->phase=HOLD;return;}if(freefield(s)&&settled(s)&&s->trainerflag){if(++g->stable>=STABLE)g->phase=DONE;}else g->stable=0;return;}g->phase=HOLD;
}
static inline bool resume_wild(Gate*g,const Sample*s){return false;}
static inline bool arm_save(Gate*g,const Sample*s){return false;}
static inline bool permit(Gate*g,const Sample*s,enum intent i,unsigned k){
 if(!k)return i==WAIT;
 if(s->in||s->transition||s->fading)return false;
 if(i==BOOT_KEY){static const uint32_t c[]={0x081a120d,0x0827e171,0x0827e171,0x081be8f9};static const unsigned keys[]={8,8,1,1};return g->phase==BOOT&&g->boot<4&&s->cb==c[g->boot]&&k==keys[g->boot]&&!s->flags&&(g->boot==0||(s->counter==115&&s->mapg==0&&s->mapn==25&&s->x==8&&s->y==15));}
 if(g->phase!=FIELD_NAV||!exact_field(s)||s->keys||s->choice||s->menu||s->savecb)return false;
 if(i==NAV&&g->talkstage==0&&freefield(s)){return s->facing!=3&&k==32;}
 if(i!=TALK||k!=1)return false;
 if(g->talkstage==0&&freefield(s)&&settled(s))return s->x==8&&s->y==15&&s->facing==3;
 if(g->talkstage==1)return speech_prompt(s)&&s->pchar==FIELD_TEXT+16;
 if(g->talkstage==2)return speech_prompt(s)&&s->pchar==FIELD_TEXT+47;
 if(g->talkstage==3)return speech_final(s);
 return false;
}
static inline void accepted(Gate*g,const Sample*s,enum intent i,unsigned k){if(i==BOOT_KEY)g->boot++;if(i==TALK)g->talkstage++;}
#endif
