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
static const unsigned char* guest(uint32_t a,size_t n){unsigned char*b=board();if(a>=0x2000000&&a<=0x2040000&&n<=0x2040000-a)return *(unsigned char**)(b+0x28)+a-0x2000000;if(a>=0x3000000&&a<=0x3008000&&n<=0x3008000-a)return *(unsigned char**)(b+0x30)+a-0x3000000;return NULL;}
static uint32_t r32(uint32_t a){const unsigned char*p=guest(a,4);return p?u32(p):0;}
static unsigned r8(uint32_t a){const unsigned char*p=guest(a,1);return p?*p:0;}
static unsigned r16(uint32_t a){const unsigned char*p=guest(a,2);return p?u16(p):0;}
static void writefile(const char *name,const void*p,size_t n){FILE*f=fopen(name,"wb");if(!f||fwrite(p,1,n,f)!=n||fclose(f))die("write");}
static Sample sample(void){
 Sample s={0}; uint32_t sb=r32(0x30040c4); unsigned o=r8(0x20033c4+5);uint32_t a=0x20033f0+o*36;
 s.valid=guest(sb,0x3300)!=NULL&&o<16&&(r8(a)&1)&&(r8(a+2)&1);
 s.cb=r32(0x30055c4);s.cb1=r32(0x30055c0);s.saved=r32(0x30055c8);s.in=!!(r8(0x30059f9)&2);
 s.flags=r32(0x2001ab4);s.outcome=r8(0x2001b3e);s.counter=r32(0x3005af4);s.mapg=r8(sb+4);s.mapn=r8(sb+5);s.party=r8(0x2038eb1);
 s.x=(int16_t)r16(sb);s.y=(int16_t)r16(sb+2);s.ox=(int16_t)r16(a+16)-7;s.oy=(int16_t)r16(a+18)-7;s.facing=r8(a+24)&15;s.trainer=r16(0x20023a2);s.trainerflag=!!(r8(sb+0x1898+0x657/8)&(1u<<(0x657%8)));
 s.locked=r8(0x3001f74);s.scriptstatus=r8(0x3001f75);s.scriptmode=r8(0x3001f79);s.native=r32(0x3001f7c);s.script=r32(0x3001f80);s.fading=!!(r32(0x20385b8)&0x80000000u);
 s.menu=r32(0x3005b30);s.savecb=r32(0x203d558);s.cursor=r8(0x203d572);s.numactions=r8(0x203d55c);s.action=s.cursor<10?r8(0x203d560+s.cursor):255;s.yescursor=r8(0x20383d2);
 static const unsigned char cybil_text[]={0xd3,0xe3,0xe9,0x0,0xe0,0xe3,0xe3,0xdf,0x0,0xe7,0xe8,0xe6,0xe3,0xe2,0xdb,0xad,0xfb,0xc1,0xe3,0xe3,0xd8,0x0,0xe8,0xe6,0xd5,0xdd,0xe2,0xd9,0xe6,0xe7,0x0,0xe7,0xd9,0xd9,0xdf,0x0,0xe8,0xe3,0xe9,0xdb,0xdc,0xfe,0xe3,0xe4,0xe4,0xe3,0xe2,0xd9,0xe2,0xe8,0xe7,0x0,0xdd,0xe2,0xe7,0xe8,0xdd,0xe2,0xd7,0xe8,0xdd,0xea,0xd9,0xe0,0xed,0xad,0xff};
 s.boxmode=r8(0x20033b1);s.boxvisible=r8(0x20033b2);s.introtext=r32(0x20023a4);s.keys=r32(0x30055ec)|r32(0x30055e8);s.disabled=r8(0x203dd54);s.autoscroll=!!(r8(0x203dd50)&4);
 const unsigned char*txt=guest(FIELD_TEXT,sizeof cybil_text);s.textmatch=txt&&!memcmp(txt,cybil_text,sizeof cybil_text);
 uint32_t pr=r32(0x203dd4c);unsigned count=0;while(pr&&count++<16){if(!guest(pr,48)||(pr&3)){s.activeprinters=255;break;}unsigned bits=r8(pr+0x23);if(bits&0x40){s.activeprinters++;if((bits&0xc0)==0xc0&&!r8(pr+4)&&!r8(pr+8)&&!r32(pr+0x1c)){s.printervalid=1;s.printer=pr;s.pchar=r32(pr);s.pstate=r8(pr+0x24);s.pprompt=s.pchar>FIELD_TEXT&&s.pchar<FIELD_TEXT_END?r8(s.pchar-1):0;}}pr=r32(pr+0x2c);}if(pr)s.activeprinters=255;
 for(unsigned j=0;j<16;j++){uint32_t t=0x3005b34+j*40;if(r8(t+4)){uint32_t f=r32(t);if(f==0x80c53e5u||f==0x80c544du)s.transition=1;if(f==0x826541du)s.starttask=1;if(f==0x816d0c1u){s.drawcount++;s.drawstate=r16(t+8);s.slide=r16(t+24);}if(f==0x8252cf5u||f==0x8252e6du||f==0x8252da9u||f==0x82529b9u||f==0x8174465u)s.choice=1;}}

 return s;
}
/* Disposable manual menu and field controls only. No writes to guest RAM,
 * no route replay, no forced battle choices. Stop at any battle. */
static unsigned species(unsigned i){return r16(0x20390f8+96*i+32)&2047;}
static void snap(void){Sample s=sample();writefile("setup-screen.rgba",pixels,240*160*4);printf("S %lu cb %08x cb1 %08x counter %u in %u fade %u map %u,%u xy %d,%d party %u menu %08x savecb %08x action %u cursor %u",frame,s.cb,s.cb1,s.counter,s.in,s.fading,s.mapg,s.mapn,s.x,s.y,s.party,s.menu,s.savecb,s.action,s.cursor);for(unsigned i=0;i<6;i++)printf(" %u:%u/%u",species(i),r16(0x20390f8+96*i+82),r16(0x20390f8+96*i+84));puts("");fflush(stdout);}
static bool wild_seen, escaped;
static bool wild_scope(Sample s){return s.in&&s.flags==WILD&&s.saved==WILD_END&&s.counter==113&&s.party==6&&r8(0x02001ab8)==2&&!s.outcome;}
static unsigned cmd0(void){uint32_t res=r32(0x02001c6c);return guest(res,0x1110)?r8(res+16):255;}
static bool action_wait(void){return wild_scope(sample())&&r32(0x03002e64)==0x08093f49u&&(r8(0x02001bd4)<=1||(r8(0x02001bd4)==2&&cmd0()==17))&&!(r32(0x02001d2c)&1)&&r32(0x03002e44)==0x08061cc5u;}
static bool menu_wait(void){return wild_scope(sample())&&(r32(0x02001d2c)&1)&&cmd0()==17&&r32(0x03002e44)==0x08065781;}
static unsigned run_confirmed, failure_ack, success_ack, encounters, failure_age, success_age, last_key; static bool was_battle;
static unsigned string_id(void){uint32_t res=r32(0x02001c6c);return guest(res,0x1110)?r16(res+18):65535;}
static bool text_matches(const unsigned char *expected,size_t n){const unsigned char *p=guest(0x0200216c,n);return p&&!memcmp(p,expected,n);}
static const unsigned char failed216[]={0xd3,0xe3,0xe9,0x00,0xd7,0xd5,0xe2,0xb4,0xe8,0x00,0xd9,0xe7,0xd7,0xd5,0xe4,0xd9,0xab,0xfb,0xff};
static const unsigned char failed264[]={0xd3,0xe3,0xe9,0x00,0xd7,0xe3,0xe9,0xe0,0xd8,0xe2,0xb4,0xe8,0x00,0xdb,0xd9,0xe8,0x00,0xd5,0xeb,0xd5,0xed,0xab,0xfb,0xff};
static const unsigned char success213[]={0xfc,0x10,0x11,0x00,0xd3,0xe3,0xe9,0x00,0xdb,0xe3,0xe8,0x00,0xd5,0xeb,0xd5,0xed,0x00,0xe7,0xd5,0xda,0xd9,0xe0,0xed,0xab};
static bool failed_run_wait(void){return wild_scope(sample())&&run_confirmed>failure_ack&&(r32(0x02001d2c)&1)&&cmd0()==15&&r32(0x03002e44)==0x0806a76du&&r32(0x03002e64)==0x08096461u&&r8(0x02001bd4)==5&&r32(0x02001b40)==0x082ea32cu&&((string_id()==216&&text_matches(failed216,sizeof failed216))||(string_id()==264&&text_matches(failed264,sizeof failed264)));}
static bool success_run_wait(void){Sample s=sample();return s.in&&s.flags==WILD&&s.saved==WILD_END&&s.counter==113&&s.party==6&&r8(0x02001ab8)==2&&s.outcome==4&&run_confirmed>0&&!success_ack&&(r32(0x02001d2c)&1)&&cmd0()==15&&r32(0x03002e44)==0x0806a76du&&r32(0x03002e64)==0x0808f425u&&r32(0x02001b40)==0x082ea318u&&string_id()==213&&text_matches(success213,sizeof success213); }
/* Native B cancellation, never choose a move. Only after a confirmed failed
 * Run acknowledgement, with a genuinely injured living lead. */
static bool move_cancel_wait(void){return wild_scope(sample())&&failure_ack&&run_confirmed>=failure_ack&&(r32(0x02001d2c)&1)&&cmd0()==19&&r32(0x03002e44)==0x080647ddu&&r32(0x03002e64)==0x08093f49u&&r8(0x02001bd4)==3&&r16(0x02001ecc+42)>0&&r16(0x02001ecc+42)<r16(0x02001ecc+46);}
static bool allow(unsigned k){Sample s=sample();if(s.in){if(success_run_wait()&&!s.fading)return k==1&&success_age>=80;if(!wild_scope(s)||s.fading)return false;unsigned cur=r8(0x02001e50);if(failed_run_wait())return k==1&&failure_age>=80;if(move_cancel_wait())return k==2;if(action_wait())return k==2;if(!menu_wait())return false;return (k==16&&!(cur&1))||(k==128&&!(cur&2))||(k==1&&cur==3);}return !s.transition&&!s.fading&&(k==1||k==2||k==4||k==8||k==16||k==32||k==64||k==128||k==256||k==512);}
static void tick(unsigned k){if(k==1&&success_run_wait())success_ack++;else if(k==1&&failed_run_wait())failure_ack++;else if(k==1&&menu_wait()&&r8(0x02001e50)==3)run_confirmed++;setkeys(core,k);uint32_t old=u32(board()+0x14d8);runframe(core);setkeys(core,0);if(u32(board()+0x14d8)!=old+1)die("frame delta");frame++;Sample s=sample();if(s.in&&!was_battle){if(++encounters>3)die("bounded encounter limit");run_confirmed=failure_ack=success_ack=failure_age=success_age=0;}was_battle=s.in;last_key=k;failure_age=failed_run_wait()?failure_age+1:0;success_age=success_run_wait()?success_age+1:0;if(s.in){if(s.saved!=WILD_END||(s.flags!=0&&s.flags!=WILD)||(s.cb==BATTLE_MAIN&&s.flags!=WILD)){printf("HOLD flags=%u saved=%08x\n",s.flags,s.saved);snap();die("nonwild hold");}wild_seen=true;printf("W %lu ctl %08x exec %x cursor %u hp %u/%u enemy %u hp %u speed %u outcome %u key %u cmd %u main %08x comm %u\n",frame,r32(0x03002e44),r32(0x02001d2c),r8(0x02001e50),r16(0x02001ecc+42),r16(0x02001ecc+46),r16(0x02001ecc+152)&2047,r16(0x02001ecc+152+42),r16(0x02001ecc+152+6),s.outcome,k,cmd0(),r32(0x03002e64),r8(0x02001bd4));printf("P %lu script %08x string %u runs %u ack %u text ",frame,r32(0x02001b40),string_id(),run_confirmed,failure_ack);for(unsigned j=0;j<24;j++)printf("%02x",r8(0x0200216c+j));puts("");if(s.outcome&&s.outcome!=4&&s.outcome!=1){snap();die("unexpected outcome");}}else if(wild_seen&&!escaped){if(s.outcome==4)escaped=true;else if(s.outcome==1){puts("WILD WON, no wounded fixture");escaped=true;}}if(s.counter&&s.counter!=113&&s.counter!=114)die("unexpected counter");}
/* A subsequent neutral request must not silently advance past a captured
 * action boundary. One neutral release is allowed following a real key. */
static bool decision_hold(void){return action_wait()||menu_wait()||move_cancel_wait();}
static bool prompt_ready(void){return (failed_run_wait()&&failure_age>=80)||(success_run_wait()&&success_age>=80);}
static bool neutral_hold(void){return (decision_hold()&&!last_key)||prompt_ready();}
static void hook(void*c){if(c!=core)die("core identity");pixels=calloc(240*160,4);unsigned char*r=(unsigned char*)c+0x1678;*(unsigned char**)(r+0x110)=pixels;*(int*)(r+0x118)=240;void(*assoc)(void*,void*)=dlsym(RTLD_DEFAULT,"GBAVideoAssociateRenderer");if(!assoc)die("renderer");assoc(board()+0xc90,r);bool(*load)(void*,const char*,bool)=dlsym(RTLD_DEFAULT,"mCoreLoadSaveFile");if(!load||!load(c,sav,true))die("load");void*p=NULL;size_t n=clone(c,&p);unsigned char original[131072];FILE*f=fopen(sav,"rb");if(!f||fread(original,1,sizeof original,f)!=sizeof original||fclose(f)||n!=sizeof original||memcmp(p,original,n))die("initial flash differs");free(p);puts("Native temporary flash clone matched");tick(0);snap();char line[128];while(fgets(line,sizeof line,stdin)){unsigned n,k;char extra;if(!strcmp(line,"quit\n"))_exit(0);if(!strcmp(line,"export\n")){Sample s=sample();if(!s.valid||s.in||s.transition||s.fading||s.cb!=FIELD||s.cb1!=FIELD1||s.counter!=114||s.party!=6||!((!s.locked&&!s.menu&&!s.savecb)||(s.menu==0x08266dbdu&&s.savecb==0x08266f29u&&s.action==5))){puts("REJECT export scope");snap();continue;}void*a=NULL,*b=NULL;size_t an=clone(c,&a),bn=clone(c,&b);if(an!=131072||bn!=an||!a||!b||memcmp(a,b,an))die("clone");writefile("healer-export.sav",a,an);free(a);free(b);puts("Native flash exported");snap();continue;}if(sscanf(line,"%u %u %c",&n,&k,&extra)!=2||!n||n>600||(k&&(n>32||!allow(k)||(sample().in&&n!=1)))){puts("REJECT command scope");snap();continue;}if(!k&&neutral_hold()){puts("HOLD native decision or exact prompt");snap();continue;}printf("INPUT %lu %u %u\n",frame,n,k);for(unsigned i=0;i<n;i++){if(k&&!allow(k))break;tick(k);Sample q=sample();if(q.in&&!k&&neutral_hold())break;}snap();}die("stdin");}
static int ph(struct dl_phdr_info*p,size_t n,void*u){if(!p->dlpi_name||!p->dlpi_name[0]){base=p->dlpi_addr;return 1;}return 0;}
#ifndef SG_BRIDGE_UNIT_TEST
__attribute__((constructor))
#endif
static void init(void){
#ifndef SG_BRIDGE_UNIT_TEST
 const char*auth=getenv("SG_PATCH66_WOUNDED_SETUP_AUTHORIZED");if(!auth||strcmp(auth,"yes"))die("setup authorization");
#endif
 dl_iterate_phdr(ph,NULL);rom=getenv("TEST_ROM");sav=getenv("TEST_SAVE");if(!rom||!sav)die("paths");}
__attribute__((noinline))int open(const char*p,int flags,...){mode_t mode=0;bool has=(flags&O_CREAT)||((flags&O_TMPFILE)==O_TMPFILE);if(has){va_list ap;va_start(ap,flags);mode=va_arg(ap,int);va_end(ap);}if(!realopen)realopen=dlsym(RTLD_NEXT,"open");int fd=has?realopen(p,flags,mode):realopen(p,flags);if(rom&&!strcmp(p,rom)&&(uintptr_t)__builtin_return_address(0)==base+0x86f89){if(fd<0||(flags&O_ACCMODE)!=O_RDONLY)die("rom open");if(++opens==2){core=*(void**)(base+0x173e48);if(!core)die("core missing");uintptr_t*w=core;if(w[0x13e0/8]!=base+0x66570||w[0x13d8/8]!=base+0x66580||w[0x1408/8]!=base+0x66510||w[0x1520/8]!=base+0x673a0||w[0x1398/8]!=base+0x65dd0)die("ABI mismatch");runframe=(void*)w[0x13d8/8];setkeys=(void*)w[0x1408/8];clone=(void*)w[0x1520/8];w[0x13e0/8]=(uintptr_t)hook;}}return fd;}
