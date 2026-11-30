#define _GNU_SOURCE
#include <dlfcn.h>
#include <link.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <stdbool.h>
#include <sys/stat.h>
#include "admission.h"
#include "replacement_probe.h"
static uintptr_t base; static void *core; static void(*runframe)(void*); static void(*setkeys)(void*,unsigned); static size_t(*clone)(void*,void**); static unsigned char *pixels; static unsigned long frame; static unsigned opens; static int (*realopen)(const char*,int,...); static const char *rom,*sav;
static void die(const char*s){fprintf(stderr,"ERROR %s\n",s);_exit(2);}
static uint32_t u32(const void *p){uint32_t a;memcpy(&a,p,4);return a;} static uint16_t u16(const void*p){uint16_t a;memcpy(&a,p,2);return a;}
static unsigned char* board(void){return *(unsigned char**)((char*)core+8);}
static const unsigned char* guest(uint32_t a,size_t n){unsigned char*b=board();if(a>=0x02000000&&a<=0x02040000&&n<=0x02040000-a)return *(unsigned char**)(b+0x28)+a-0x02000000;if(a>=0x03000000&&a<=0x03008000&&n<=0x03008000-a)return *(unsigned char**)(b+0x30)+a-0x03000000;return NULL;}
static uint32_t r32(uint32_t a){const unsigned char*p=guest(a,4);return p?u32(p):0;}
static unsigned r8(uint32_t a){const unsigned char*p=guest(a,1);return p?*p:0;}
static unsigned r16(uint32_t a){const unsigned char*p=guest(a,2);return p?u16(p):0;}
static void writefile(const char *name,const void*p,size_t n){FILE*f=fopen(name,"wb");if(!f||fwrite(p,1,n,f)!=n||fclose(f))die("write");}
static void snap(void){writefile("screen.rgba",pixels,240*160*4);uint32_t s=r32(0x030040c4); unsigned o=r8(0x020033c4+5); uint32_t a=0x020033f0+o*36; printf("F %lu map %u,%u savepos %d,%d obj %d,%d facing %u party %u counter %u cb %08x battle %08x flags %u %u %u lab %u rival %u\n",frame,r8(s+4),r8(s+5),(int16_t)r16(s),(int16_t)r16(s+2),(int16_t)r16(a+16)-7,(int16_t)r16(a+18)-7,r8(a+24)&15,r8(0x02038eb1),r32(0x03005af4),r32(0x030055c4),r32(0x02001ab4),(r8(s+0x1898+0x110/8)>>(0x110%8))&1,(r8(s+0x1898+0x296/8)>>(0x296%8))&1,(r8(s+0x1898+0x36b/8)>>(0x36b%8))&1,r16(s+2*(0x4052-0x325f)),r16(s+2*(0x40de - 0x325f)));fflush(stdout);}
/* Read-only single-battle receipt/target witness. The guest owns all state.
 * Receipt phase may change within one frame; log what is sampled, not a
 * fabricated intermediate. The existing B trace retains its original grammar. */
static bool single_witness(uint32_t v[32]){
 uint32_t res=r32(0x02001c6c),flags=r32(0x02001ab4);
 if(!(r8(0x030059f9)&2)||r32(0x030055c4)!=BATTLE_MAIN||r8(0x02001ab8)!=2||(flags!=4u&&flags!=8u&&flags!=12u)||!guest(res,0x1110))return false;
 unsigned n=0;v[n++]=flags;v[n++]=res;v[n++]=r16(0x02001d40);v[n++]=r32(0x02001d2c);v[n++]=r32(0x02001b58);v[n++]=r32(0x030001a4);v[n++]=r32(0x02001b5c);v[n++]=r8(0x02001d42);v[n++]=r8(0x02001b3c)|(r8(0x02001e3a)<<8)|(r16(0x02001e4c)<<16);v[n++]=r32(0x02001d14);v[n++]=r32(0x03002e44);v[n++]=r32(res+16);v[n++]=r32(res+2064);
 /* sSGReconstructionReceipt: 56 bytes; resources/turn/party/phase/mask and native payload. */
 for(unsigned j=0;j<14;j++)v[n++]=r32(0x02002408+4*j);
 v[n++]=r32(0x02001ecc+37); /* exact four PP bytes (unaligned safe memcpy) */
 v[n++]=r16(0x02001ecc+42)|(r16(0x02001ecc+152+42)<<16); /* HP pair */
 v[n++]=r16(0x02001ecc)|(r16(0x02001ecc+152)<<16); /* species pair */
 v[n++]=r8(0x020024b8); /* existing auto-used witness */
 v[n++]=r32(0x030055e8)|r32(0x030055ec); /* guest key observation */
 return n==32;
}
static void trace_single(void){
 static uint32_t prev[32];static bool active;uint32_t v[32]={0};
 if(!single_witness(v)){active=false;return;}
 if(!active||memcmp(v,prev,sizeof v)){printf("R %lu",frame);for(unsigned i=0;i<32;i++)printf(" %08x",v[i]);puts("");memcpy(prev,v,sizeof v);active=true;}
}
/* Periodic read-only heartbeat only for the exact native intro wait.
 * Change-only tracing otherwise can hide a completely static stalled message. */
static bool intro_heartbeat(const uint32_t *v,unsigned n,unsigned long f){
 if(n!=95||f%60||v[0]!=TRAINER||!v[93]||v[92]!=0x080904edu||(v[89]&255u)!=2u)return false;
 unsigned state=v[94],actor=state==10?1u:0u;
 if((state!=8&&state!=10&&state!=16)||v[3]!=(1u<<actor))return false;
 unsigned i=13+actor*9;
 return v[i]==0x0806a76du&&(v[i+1]&255u)==15u&&(v[i+1]>>16)==(state==8?0u:1u);
}
/* Exact owned-faint wait heartbeat; read-only, no new admission. */
static bool faint_heartbeat(const uint32_t *v,unsigned n,unsigned long f){
 if(n!=95||f%60||v[0]!=TRAINER||!v[1]||!v[93]||v[92]!=0x08096461u||v[79]!=0x082ea1c1u||!v[86]||!v[87]||(v[89]&255u)!=2u||((v[88]>>16)&255u))return false;
 unsigned victim=v[85],exec=v[3];if((victim!=0u&&victim!=2u)||(v[19+9*victim]>>16)||!(exec==1u||exec==2u||exec==4u||exec==8u))return false;
 unsigned actor=exec==1u?0u:exec==2u?1u:exec==4u?2u:3u,i=13+actor*9;
 return v[i]==0x0806a76du&&v[i+1]==0x001a000fu;
}
/* Residual opposing faint: observation only, no new input or admission.
 * All addresses below are Patch26 pins; repin before Patch27 execution. */
static bool foe_faint_heartbeat(const uint32_t *v,unsigned n,unsigned long f){
 if(n!=95||f%60||v[0]!=TRAINER||!v[1]||v[82]!=v[1]||!v[93]||v[8]||v[92]!=0x0809728du||v[79]!=0x082ea1c1u||!v[86]||!v[87]||(v[89]&255u)!=2u||((v[88]>>16)&255u))return false;
 unsigned foe=v[85];if((foe!=1u&&foe!=3u)||v[3]!=(1u<<foe)||(v[7]&(5u|(1u<<foe)))||(v[9]&255u)!=foe)return false;
 unsigned i=13+foe*9;
 return v[i]==0x0806a76du&&v[i+1]==0x001a000fu&&!(v[19+9*foe]>>16)&&(v[19]>>16)&&(v[37]>>16)&&v[2]&&v[2]==(v[83]&65535u)+1u&&((v[84]>>16)&255u)==5u;
}
/* Full continuation per-frame watchdog: same exact recorded scopes as the
 * retained Python watchers; no new input. Heartbeat time gate is bypassed
 * only for evaluating the predicate on each already-observed frame. */
static bool fc_watch_enabled,fc_watch_hit;
static unsigned fc_watch_kind;
static unsigned long fc_watch_start;
static uint32_t fc_watch_identity[18];
static void fc_watch(const uint32_t*v,unsigned n){
 if(!fc_watch_enabled)return;
 unsigned kind=0;uint32_t key[18]={0};
 if(v&&n==95){
  if(faint_heartbeat(v,n,60)){unsigned fields[]={0,1,2,3,5,6,7,79,82,83,84,85,86,87,92,93};for(unsigned i=0;i<16;i++)key[i]=v[fields[i]];kind=1;}
  else if(foe_faint_heartbeat(v,n,60)){unsigned fields[]={0,1,2,3,4,5,6,7,79,82,83,84,85,86,87,92,93};for(unsigned i=0;i<17;i++)key[i]=v[fields[i]];kind=2;}
 }
 if(!kind||kind!=fc_watch_kind||memcmp(key,fc_watch_identity,sizeof key)){fc_watch_kind=kind;memcpy(fc_watch_identity,key,sizeof key);fc_watch_start=frame;}
 if(kind&&frame-fc_watch_start>=1200)fc_watch_hit=true;
}
#include "residual_owned_watch.h"
static ResidualOwnedWatch residual_owned;
static bool residual_tick(const uint32_t*v,unsigned n){
 bool neutral=true;for(unsigned i=0;i<5;i++)if(r16(0x030055e8+2*i))neutral=false;
 return rw_observe(&residual_owned,frame,v,n,neutral);
}
#include "residual_mixed_watch.h"
static ResidualMixedWatch residual_mixed;
static void mixed_tick(const uint32_t*v,unsigned n){
 bool neutral=true;unsigned keys[5];for(unsigned i=0;i<5;i++){keys[i]=r16(0x030055e8+2*i);if(keys[i])neutral=false;}
 /* Native scripting battler byte, plus all five actual raw/processed keys. */
 uint32_t detail=r8(0x02001b00+23);
 if(mw_scope(v,n)){printf("MF %lu %u",frame,detail);for(unsigned i=0;i<5;i++)printf(" %u",keys[i]);puts("");}
 mw_observe(&residual_mixed,frame,v,n,neutral,detail);
}
#include "residual_exp_watch.h"
static ResidualExpWatch residual_exp;
/* Linked Patch28 offsets: SGReconstructionDoubleExpNotice, Cmd_getexp,
 * HandleFaintedMonActions. No guest writes. Invalid reads cannot admit input.
 * Details form part of unchanged-wait identity, not a gameplay permission. */
static void exp_tick(const uint32_t*v,unsigned n){
 bool team=tx_scope(v,n);
 if(!rx_scope(v,n)&&!team){rx_observe(&residual_exp,frame,v,n,NULL,false);return;}
 uint32_t d[RX_NATIVE_WORDS]={0},bs=v[93],res=v[1];
 bool valid=guest(bs,team?0x10b:0x10a)!=NULL&&guest(res,16)!=NULL;
 if(valid){
  d[0]=r8(0x02001b00+28);d[1]=r8(bs+0x107);d[2]=r8(bs+0x108);d[3]=r32(bs+0x101);d[4]=r16(bs+0x105);d[5]=r32(res+12);d[6]=r32(bs+0xc4)&0x00fff000u;d[7]=r8(bs+0x109)|(r8(0x02001e3a)<<8);
  if(team)d[7]|=(uint32_t)r8(bs+0x10a)<<16;
  if(d[1]<6){d[8]=r32(0x020390f8+96*d[1]);d[9]=r32(0x020390fc+96*d[1]);}
 }
 bool neutral=true;unsigned keys[5];for(unsigned i=0;i<5;i++){keys[i]=r16(0x030055e8+2*i);if(keys[i])neutral=false;}
 printf("%s %lu %u",team?"TX":"RX",frame,valid);for(unsigned i=0;i<RX_NATIVE_WORDS;i++)printf(" %08x",d[i]);for(unsigned i=0;i<5;i++)printf(" %u",keys[i]);puts("");
 rx_observe(&residual_exp,frame,v,n,valid?d:NULL,neutral);
}
static void trace(void){
 static uint32_t previous[128]; static int active;
 uint32_t b=r32(0x02001ab4),res=r32(0x02001c6c); unsigned in=r8(0x030055c0+0x439)&2;
 if(!in||!res||!guest(res,0x1110)){fc_watch(NULL,0);residual_tick(NULL,0);mixed_tick(NULL,0);exp_tick(NULL,0);if(active){printf("BEND %lu outcome %u flags %08x\n",frame,r8(0x02001b3e),b);active=0;}return;}
 uint32_t v[128]={0};unsigned n=0;
 v[n++]=b;v[n++]=res;v[n++]=r16(0x02001d40);v[n++]=r32(0x02001d2c);v[n++]=r32(0x02001b58);v[n++]=r32(0x02001b5c);v[n++]=r32(0x02001b60);v[n++]=r8(0x02001d42);v[n++]=r8(0x02001b3e);v[n++]=r8(0x02001b3c)|(r8(0x02001e3a)<<8)|(r16(0x02001e4c)<<16);v[n++]=r32(0x02001d14);v[n++]=r32(0x02001d18);v[n++]=r32(0x02001d1c);
 for(unsigned i=0;i<4;i++){uint32_t m=0x02001ecc+i*152;v[n++]=r32(0x03002e44+i*4);v[n++]=r32(res+16+i*512);v[n++]=r32(res+16+2048+i*512);v[n++]=r32(m+12);v[n++]=r32(m+16);v[n++]=r32(m+36);v[n++]=r32(m+40);v[n++]=r32(m+44);v[n++]=r16(m);}
 for(unsigned i=0;i<2;i++){uint32_t a=0x02002440+i*60;for(unsigned j=0;j<15;j++)v[n++]=r32(a+j*4);}
 v[n++]=r32(0x02001b40);v[n++]=r32(0x02001bd4);v[n++]=r32(0x02001bd8);v[n++]=r32(0x020023f4);v[n++]=r32(0x020023f8);v[n++]=r32(0x020023fc);v[n++]=r8(0x02001ea9);uint32_t pr=r32(0x0203dd4c);v[n++]=pr;v[n++]=r32(pr);v[n++]=r32(pr+0x20);v[n++]=r32(pr+0x24);v[n++]=r32(0x02001b00);v[n++]=r32(0x02001b04);v[n++]=r32(0x03002e64);uint32_t bs=r32(0x02001abc);v[n++]=bs;v[n++]=(r16(bs+0xc8)>>4)&255;fc_watch(v,n);residual_tick(v,n);mixed_tick(v,n);exp_tick(v,n);if(!active||memcmp(v,previous,sizeof v)||intro_heartbeat(v,n,frame)||faint_heartbeat(v,n,frame)||foe_faint_heartbeat(v,n,frame)||(rw_scope(v,n)&&frame%60==0)||residual_owned.hit||rx_scope(v,n)||tx_scope(v,n)||residual_exp.hit||mw_scope(v,n)||residual_mixed.hit){printf("B %lu",frame);for(unsigned i=0;i<n;i++)printf(" %08x",v[i]);puts("");memcpy(previous,v,sizeof v);active=1;}
}

#include "enemy_witness.h"
#include "tactical32.h"
static Gate gate;
/* Sample terminal party only at the existing stable field admission. */
static bool tactical37_party(const Sample*s,unsigned previous_stable){
 if(previous_stable>=STABLE || gate.stable!=STABLE || (gate.phase!=WILD_RETURN&&gate.phase!=SAVE_READY) || !freefield(s)||!settled(s)||s->counter!=115||s->party!=6||s->menu||s->savecb)return false;
 const unsigned char*p=guest(0x020390f8,576);if(!p)return false;
 printf("P37 %lu %u ",frame,gate.phase);print_hex_bytes(p,576);puts("");return true;
}

static Sample sample(void){
 Sample s={0}; uint32_t sb=r32(0x030040c4); unsigned o=r8(0x020033c4+5);uint32_t a=0x020033f0+o*36;
 s.valid=guest(sb,0x3300)!=NULL&&o<16&&(r8(a)&1)&&(r8(a+2)&1);
 s.cb=r32(0x030055c4);s.cb1=r32(0x030055c0);s.saved=r32(0x030055c8);s.in=!!(r8(0x030059f9)&2);
 s.flags=r32(0x02001ab4);s.outcome=r8(0x02001b3e);s.counter=r32(0x03005af4);s.mapg=r8(sb+4);s.mapn=r8(sb+5);s.party=r8(0x02038eb1);
 s.x=(int16_t)r16(sb);s.y=(int16_t)r16(sb+2);s.ox=(int16_t)r16(a+16)-7;s.oy=(int16_t)r16(a+18)-7;s.facing=r8(a+24)&15;s.trainer=r16(0x020023a2);s.trainerflag=!!(r8(sb+0x1898+0x7e6/8)&(1u<<(0x7e6%8)));
 s.locked=r8(0x03001f74);s.scriptstatus=r8(0x03001f75);s.scriptmode=r8(0x03001f79);s.native=r32(0x03001f7c);s.script=r32(0x03001f80);s.fading=!!(r32(0x020385b8)&0x80000000u);
 s.menu=r32(0x03005b30);s.savecb=r32(0x0203d558);s.cursor=r8(0x0203d572);s.numactions=r8(0x0203d55c);s.action=s.cursor<10?r8(0x0203d560+s.cursor):255;s.yescursor=r8(0x020383d2);
 static const unsigned char cybil_text[]={0xc3,0xb4,0xe1,0x00,0xdd,0xe2,0x00,0xd5,0x00,0xe7,0xe0,0xe9,0xe1,0xe4,0xad,0xfb,0xc7,0xd5,0xed,0xd6,0xd9,0x00,0xdd,0xe8,0xb4,0xe7,0x00,0xe8,0xdc,0xd9,0x00,0xdb,0xd9,0xd5,0xe6,0x00,0xc3,0xb4,0xe1,0x00,0xe9,0xe7,0xdd,0xe2,0xdb,0xad,0xfb,0xc6,0xd9,0xe8,0xb4,0xe7,0x00,0xd6,0xd5,0xe8,0xe8,0xe0,0xd9,0x00,0xda,0xe3,0xe6,0x00,0xd5,0x00,0xd7,0xdc,0xd5,0xe2,0xdb,0xd9,0x00,0xe3,0xda,0x00,0xe4,0xd5,0xd7,0xd9,0xab,0xff};
 s.boxmode=r8(0x020033b1);s.boxvisible=r8(0x020033b2);s.introtext=r32(0x020023a4);s.keys=r32(0x030055ec)|r32(0x030055e8);s.disabled=r8(0x0203dd54);s.autoscroll=!!(r8(0x0203dd50)&4);
 const unsigned char*txt=guest(FIELD_TEXT,sizeof cybil_text);s.textmatch=txt&&!memcmp(txt,cybil_text,sizeof cybil_text);
 uint32_t pr=r32(0x0203dd4c);unsigned count=0;while(pr&&count++<16){if(!guest(pr,48)||(pr&3)){s.activeprinters=255;break;}unsigned bits=r8(pr+0x23);if(bits&0x40){s.activeprinters++;if((bits&0xc0)==0xc0&&!r8(pr+4)&&!r8(pr+8)&&!r32(pr+0x1c)){s.printervalid=1;s.printer=pr;s.pchar=r32(pr);s.pstate=r8(pr+0x24);s.pprompt=s.pchar>FIELD_TEXT&&s.pchar<FIELD_TEXT_END?r8(s.pchar-1):0;}}pr=r32(pr+0x2c);}if(pr)s.activeprinters=255;
 for(unsigned j=0;j<16;j++){uint32_t t=0x03005b34+j*40;if(r8(t+4)){uint32_t f=r32(t);if(f==0x080c53e5u||f==0x080c544du)s.transition=1;if(f==0x082666b1u)s.starttask=1;if(f==0x0816e355u){s.drawcount++;s.drawstate=r16(t+8);s.slide=r16(t+24);}if(f==0x08253f89u||f==0x08254101u||f==0x0825403du||f==0x08253c4du||f==0x081756f9u)s.choice=1;}}

 return s;
}
static void guardlog(const Sample*s){printf("T %lu stage %u pending %u age %u box %u/%u draw %u/%u slide %u choice %u keys %08x disabled %u auto %u match %u intro %08x active %u valid %u printer %08x char %08x state %u prompt %02x\n",frame,gate.talkstage,gate.talkpending,gate.talkage,s->boxmode,s->boxvisible,s->drawcount,s->drawstate,s->slide,s->choice,s->keys,s->disabled,s->autoscroll,s->textmatch,s->introtext,s->activeprinters,s->printervalid,s->printer,s->pchar,s->pstate,s->pprompt);printf("G %lu phase %u cb %08x cb1 %08x saved %08x in %u transition %u lock %u fade %u valid %u map %u,%u xy %d,%d obj %d,%d facing %d counter %u party %u flags %08x outcome %u trainer %u flag %u script %08x native %08x status %u mode %u menu %08x savecb %08x cursor %u/%u action %u yes %u task %u stable %u wild %u\n",frame,gate.phase,s->cb,s->cb1,s->saved,s->in,s->transition,s->locked,s->fading,s->valid,s->mapg,s->mapn,s->x,s->y,s->ox,s->oy,s->facing,s->counter,s->party,s->flags,s->outcome,s->trainer,s->trainerflag,s->script,s->native,s->scriptstatus,s->scriptmode,s->menu,s->savecb,s->cursor,s->numactions,s->action,s->yescursor,s->starttask,gate.stable,gate.wild_count);}
/* Exact Patch26 linked player input callbacks. Read-only, host stop only.
 * Do not wait indefinitely on a genuine human decision; never choose for it. */
static unsigned long replacement_request_frame;
static unsigned replacement_request_battler;
static bool manual_input_hold(const Sample*s){
 if(gate.phase!=ENCOUNTER || !s->in || s->cb!=BATTLE_MAIN || (s->flags!=WILD && s->flags!=TRAINER))return false;
 unsigned count=r8(0x02001ab8),exec=r32(0x02001d2c);uint32_t res=r32(0x02001c6c);
 if(count!=(s->flags==WILD?2u:4u)||!guest(res,0x1110))return false;
 for(unsigned b=0;b<count;b++){
  unsigned pos=r8(0x02001b58+b);if((pos!=0 && pos!=2)||r8(0x030001a4+b)!=1||!(exec&(1u<<b)))continue;
  uint32_t cb=r32(0x03002e44+4*b);unsigned cmd=r8(res+16+512*b);
  /* Patch26 draft: stop at the native owned replacement request, before
   * menu selection. Exact Patch26 linked player callbacks. */
  unsigned caseId=r8(res+17+512*b);
  if(s->flags==TRAINER && cmd==21u && (caseId==1u||caseId==15u)
     && (cb==0x08062fd1u||cb==0x08062f31u)
     && r16(0x02001ecc+152*b+42)==0){
   replacement_request_frame=frame;replacement_request_battler=b;gate.phase=HOLD;printf("MANUAL_REPLACEMENT_HOLD %lu battler %u controller %08x case %u\n",frame,b,cb,caseId);return true;
  }
  if((cb==0x08065781u&&cmd==17u)||((cb==0x080647ddu||cb==0x080642c9u)&&cmd==19u)){
   gate.phase=HOLD;printf("MANUAL_HOLD %lu battler %u controller %08x command %u flags %08x\n",frame,b,cb,cmd,s->flags);return true;
  }
 }
 return false;
}
/* Separate opt-in, neutral-only party menu observation. The original gate stays HOLD.
 * Request provenance is audited by the driver before this command. No choice input. */
static bool replacement_probe_used;
static RPView oc_ready;
static unsigned long oc_ready_frame;
static uint32_t oc_ready_bs;
static bool replacement_sample(RPView*v){
 memset(v,0,sizeof *v);Sample s=sample();uint32_t sb=r32(0x030040c4), res=r32(0x02001c6c);
 if(!guest(sb,0x348e)||!guest(res,0x1110)||!guest(0x020390f8,576)||s.saved!=TRAINER_END||s.outcome||s.mapg||s.mapn!=26||s.x!=46||s.y!=23)return false;
 unsigned b=r8(0x02001e81);if(b!=0&&b!=2)return false;
 v->cb=s.cb;v->controller=r32(0x03002e44+4*b);v->resources=res;v->flags=s.flags;v->exec=r32(0x02001d2c);v->keys=s.keys;v->positions=r32(0x02001b58);v->ownership=r32(0x030001a4);
 v->in=s.in;v->trainer=s.trainer;v->trainerflag=s.trainerflag;v->counter=s.counter;v->count=r8(0x02001ab8);v->party_count=s.party;v->battler=b;
 v->command=r8(res+16+512*b);v->action=r8(res+17+512*b);v->prev=r8(res+18+512*b);v->hp=r16(0x02001ecc+152*b+42);v->fade=!!(r8(0x020385ac+15)&128);
 v->style=r8(sb+0x348c);v->marker=r8(sb+0x348d);v->indices[0]=r16(0x02001b5c);v->indices[1]=r16(0x02001b60);
 for(unsigned i=0;i<6;i++){unsigned a=r8(0x02038df0+i/2);v->order[i]=i%2?a&15:a>>4;}
 v->menu_exit=r32(0x02038e00);v->menu_type=r8(0x02038e08)&15;v->menu_layout=(r8(0x02038e08)>>4)&3;v->cursor=r8(0x02038e09);v->menu_action=r8(0x02038e0b);uint32_t internal=r32(0x0203dcf8);v->internal=guest(internal,8)?internal:0;v->menu_task=v->internal?r32(v->internal):0;
 for(unsigned i=0;i<16;i++){uint32_t t=0x03005b34+40*i;if(r8(t+4)&&r32(t)==RP_TASK)v->input_tasks++;}
 memcpy(v->party,guest(0x020390f8,576),576);return true;
}
static void replacement_log(const RPView*v,enum rp_result r){
 printf("RP %lu result %u cb %08x controller %08x resources %08x battler %u exec %u fade %u cursor %u prev %u indices %u,%u order ",frame,r,v->cb,v->controller,v->resources,v->battler,v->exec,v->fade,v->cursor,v->prev,v->indices[0],v->indices[1]);
 for(unsigned i=0;i<6;i++){printf("%u",v->order[i]);}printf(" keys %08x style %u menu %u/%u/%u exit %08x task %08x internal %08x input %u party ",v->keys,v->style,v->menu_type,v->menu_layout,v->menu_action,v->menu_exit,v->menu_task,v->internal,v->input_tasks);
 for(unsigned i=0;i<6;i++){const unsigned char*p=v->party+96*i;printf("%s%08x:%08x:%u:%u:%u",i?",":"",u32(p),u32(p+4),rp_u16(p+32)&2047,rp_u16(p+82),r==RP_READY&&rp_legal(v,i));}puts("");
}
static void observe_replacement(void){
 RPProbe p={0};RPView v={0};const char*auth=getenv("SG_PATCH26_MENU_PROBE_AUTHORIZED");
 if(replacement_probe_used||!auth||strcmp(auth,"yes")||gate.phase!=HOLD||!replacement_request_frame||replacement_request_frame!=frame||!replacement_sample(&v)||v.battler!=replacement_request_battler||!rp_begin(&p,&v)){puts("MENU_PROBE_HOLD admission");return;}
 replacement_probe_used=true;replacement_log(&v,RP_CONTINUE);
 for(unsigned i=0;i<RP_LIMIT;i++){
  setkeys(core,0);uint32_t old=u32(board()+0x14d8);runframe(core);setkeys(core,0);if(u32(board()+0x14d8)!=old+1)die("menu probe frame delta");frame++;
  trace();trace_single();trace_enemy();tactical32_capture();
  if(residual_mixed.hit){puts("MENU_PROBE_HOLD mixed faint watchdog");return;}
  if(residual_exp.hit){puts("MENU_PROBE_HOLD residual EXP watchdog");return;}
  if(!replacement_sample(&v)){puts("MENU_PROBE_HOLD sample");return;}
  enum rp_result r=rp_observe(&p,&v);replacement_log(&v,r);Sample a=sample();guardlog(&a);
  if(r==RP_READY){oc_ready=v;oc_ready_frame=frame;oc_ready_bs=r32(0x02001abc);printf("MENU_PROBE_READY %lu neutral only; no selection\n",frame);return;}
  if(r==RP_REJECT){puts("MENU_PROBE_HOLD native scope");return;}
 }
 puts("MENU_PROBE_HOLD deadline");
}
#include "owner_select.h"
#include "trainer_continue.h"
static void step(unsigned n,unsigned k,enum intent intent){
 unsigned applied=0;for(unsigned i=0;i<n;i++){
  Sample before=sample();
  if(manual_input_hold(&before)||gate.phase==HOLD||gate.phase==DONE||!permit(&gate,&before,intent,k)){setkeys(core,0);printf("INPUT_HOLD %lu intent %u requested %u applied %u\n",frame,intent,k,applied);guardlog(&before);break;}
  if(k){printf("KEY %lu %u %u\n",frame+1,intent,k);guardlog(&before);}
  setkeys(core,k);uint32_t old=u32(board()+0x14d8);runframe(core);setkeys(core,0);if(u32(board()+0x14d8)!=old+1)die("frame delta");frame++;applied++;
  accepted(&gate,&before,intent,k);
  trace();trace_single();trace_enemy();tactical32_capture();Sample after=sample();enum phase oldphase=gate.phase;unsigned oldstable=gate.stable;observe(&gate,&after);manual_input_hold(&after);if(residual_owned.hit){gate.phase=HOLD;puts("RESIDUAL_OWNED_FAINT_HOLD exact unchanged native wait");}if(residual_mixed.hit){gate.phase=HOLD;puts("MIXED_FAINT_HOLD exact unchanged native wait");}if(residual_exp.hit){gate.phase=HOLD;puts("RESIDUAL_EXP_HOLD exact unchanged native wait");}guardlog(&after);tactical37_party(&after,oldstable);
  if(gate.phase==HOLD||gate.phase==DONE||(k&&(oldphase!=gate.phase||!permit(&gate,&after,intent,k))))break;
 }
 setkeys(core,0);printf("STEP_RESULT %lu %u %u %u\n",frame,n,applied,gate.phase);
}
static void hook(void*c){if(c!=core)die("core identity");pixels=calloc(240*160,4);unsigned char*r=(unsigned char*)c+0x1678;*(unsigned char**)(r+0x110)=pixels;*(int*)(r+0x118)=240;void(*assoc)(void*,void*)=dlsym(RTLD_DEFAULT,"GBAVideoAssociateRenderer");if(!assoc)die("renderer");assoc(board()+0xc90,r);bool(*load)(void*,const char*,bool)=dlsym(RTLD_DEFAULT,"mCoreLoadSaveFile");if(!load||!load(c,sav,true))die("load");void*p=NULL;size_t n=clone(c,&p);unsigned char original[131072];FILE*f=fopen(sav,"rb");if(!f||fread(original,1,sizeof original,f)!=sizeof original||fclose(f)||n!=sizeof original||memcmp(p,original,n))die("initial flash differs");free(p);puts("Native temporary flash loaded and clone matched");step(1,0,WAIT);snap();char line[128];while(fgets(line,sizeof line,stdin)){unsigned n,k;if(!strcmp(line,"quit\n")){_exit(0);}if(strcmp(line,"inspect\n")&&strcmp(line,"resume\n")&&strncmp(line,"wait ",5)&&strncmp(line,"boot ",5)&&strncmp(line,"nav ",4)&&strncmp(line,"talk ",5)){puts("TACTICAL_COMMAND_HOLD");gate.phase=HOLD;setkeys(core,0);Sample x=sample();guardlog(&x);snap();continue;}if(!strcmp(line,"continue-trainer\n")){trainer_continue();snap();continue;}if(oc_resume_frame||fc_started||fc_terminal){puts("COMMAND_HOLD terminal owner scope");Sample x=sample();guardlog(&x);snap();continue;}if(!strcmp(line,"observe-replacement\n")){observe_replacement();Sample x=sample();guardlog(&x);snap();continue;}if(!strncmp(line,"owner-select ",13)){owner_select(line);Sample x=sample();guardlog(&x);snap();continue;}if(!strcmp(line,"inspect\n")){Sample x=sample();guardlog(&x);snap();continue;}if(!strcmp(line,"resume\n")){Sample x=sample();printf("RESUME %u\n",resume_wild(&gate,&x));guardlog(&x);snap();continue;}if(!strcmp(line,"arm-save\n")){Sample x=sample();printf("ARM_SAVE %u\n",!fc_authorized()&&arm_save(&gate,&x));guardlog(&x);snap();continue;}if(!strcmp(line,"export\n")){if(gate.phase!=DONE){puts("EXPORT_HOLD");Sample x=sample();guardlog(&x);snap();continue;}void*a=NULL,*b=NULL;size_t an=clone(c,&a),bn=clone(c,&b);if(an!=131072||bn!=an||!a||!b||memcmp(a,b,an))die("clone");writefile("export.sav",a,an);free(a);free(b);puts("Exported native flash");Sample x=sample();guardlog(&x);snap();continue;}char cmd[24], extra;enum intent intent=WAIT;
 if(sscanf(line,"%23s %u %u %c",cmd,&n,&k,&extra)!=3){puts("COMMAND_HOLD");Sample x=sample();guardlog(&x);snap();continue;}
 if(!strcmp(cmd,"wait")&&k==0&&n>=1&&n<=600)intent=WAIT;
 else if(!strcmp(cmd,"boot")&&n==1&&k)intent=BOOT_KEY;
 else if(!strcmp(cmd,"nav")&&n>=1&&n<=8&&k)intent=NAV;
 else if(!strcmp(cmd,"talk")&&n==1&&k==1)intent=TALK;
 else if(!strcmp(cmd,"save")&&n==1&&k)intent=SAVE_KEY;
 else{puts("COMMAND_HOLD");Sample x=sample();guardlog(&x);snap();continue;}
 printf("INPUT %s %u %u\n",cmd,n,k);step(n,k,intent);snap();}die("stdin");}
static int ph(struct dl_phdr_info*p,size_t n,void*u){if(!p->dlpi_name||!p->dlpi_name[0]){base=p->dlpi_addr;return 1;}return 0;}
#ifndef SG_BRIDGE_UNIT_TEST
__attribute__((constructor))
#endif
static void init(void){
#ifndef SG_BRIDGE_UNIT_TEST
 const char*auth=getenv("SG_PATCH67_HEALER_NATIVE_AUTHORIZED");if(!auth||strcmp(auth,"yes"))die("tactical authorization");
#endif
 dl_iterate_phdr(ph,NULL);rom=getenv("TEST_ROM");sav=getenv("TEST_SAVE");if(!rom||!sav)die("paths");}
__attribute__((noinline))int open(const char*p,int flags,...){mode_t mode=0;bool has=(flags&O_CREAT)||((flags&O_TMPFILE)==O_TMPFILE);if(has){va_list ap;va_start(ap,flags);mode=va_arg(ap,int);va_end(ap);}if(!realopen)realopen=dlsym(RTLD_NEXT,"open");int fd=has?realopen(p,flags,mode):realopen(p,flags);if(rom&&!strcmp(p,rom)&&(uintptr_t)__builtin_return_address(0)==base+0x86f89){if(fd<0||(flags&O_ACCMODE)!=O_RDONLY)die("rom open");if(++opens==2){core=*(void**)(base+0x173e48);if(!core)die("core missing");uintptr_t*w=core;if(w[0x13e0/8]!=base+0x66570||w[0x13d8/8]!=base+0x66580||w[0x1408/8]!=base+0x66510||w[0x1520/8]!=base+0x673a0||w[0x1398/8]!=base+0x65dd0)die("ABI mismatch");runframe=(void*)w[0x13d8/8];setkeys=(void*)w[0x1408/8];clone=(void*)w[0x1520/8];w[0x13e0/8]=(uintptr_t)hook;}}return fd;}
