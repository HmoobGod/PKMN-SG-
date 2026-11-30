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
static Sample sample(void){
 Sample s={0}; uint32_t sb=r32(0x030040c4); unsigned o=r8(0x020033c4+5);uint32_t a=0x020033f0+o*36;
 s.valid=guest(sb,0x3300)!=NULL&&o<16&&(r8(a)&1)&&(r8(a+2)&1);
 s.cb=r32(0x030055c4);s.cb1=r32(0x030055c0);s.saved=r32(0x030055c8);s.in=!!(r8(0x030059f9)&2);
 s.flags=r32(0x02001ab4);s.outcome=r8(0x02001b3e);s.counter=r32(0x03005af4);s.mapg=r8(sb+4);s.mapn=r8(sb+5);s.party=r8(0x02038eb1);
 s.x=(int16_t)r16(sb);s.y=(int16_t)r16(sb+2);s.ox=(int16_t)r16(a+16)-7;s.oy=(int16_t)r16(a+18)-7;s.facing=r8(a+24)&15;s.trainer=r16(0x020023a2);s.trainerflag=!!(r8(sb+0x1898+0x657/8)&(1u<<(0x657%8)));
 s.locked=r8(0x03001f74);s.scriptstatus=r8(0x03001f75);s.scriptmode=r8(0x03001f79);s.native=r32(0x03001f7c);s.script=r32(0x03001f80);s.fading=!!(r32(0x020385b8)&0x80000000u);
 s.menu=r32(0x03005b30);s.savecb=r32(0x0203d558);s.cursor=r8(0x0203d572);s.numactions=r8(0x0203d55c);s.action=s.cursor<10?r8(0x0203d560+s.cursor):255;s.yescursor=r8(0x020383d2);
 static const unsigned char cybil_text[]={0xd3,0xe3,0xe9,0x00,0xe0,0xe3,0xe3,0xdf,0x00,0xe7,0xe8,0xe6,0xe3,0xe2,0xdb,0xad,0xfb,0xc1,0xe3,0xe3,0xd8,0x00,0xe8,0xe6,0xd5,0xdd,0xe2,0xd9,0xe6,0xe7,0x00,0xe7,0xd9,0xd9,0xdf,0x00,0xe8,0xe3,0xe9,0xdb,0xdc,0xfe,0xe3,0xe4,0xe4,0xe3,0xe2,0xd9,0xe2,0xe8,0xe7,0x00,0xdd,0xe2,0xe7,0xe8,0xdd,0xe2,0xd7,0xe8,0xdd,0xea,0xd9,0xe0,0xed,0xad,0xff};
 s.boxmode=r8(0x020033b1);s.boxvisible=r8(0x020033b2);s.introtext=r32(0x020023a4);s.keys=r32(0x030055ec)|r32(0x030055e8);s.disabled=r8(0x0203dd54);s.autoscroll=!!(r8(0x0203dd50)&4);
 const unsigned char*txt=guest(FIELD_TEXT,sizeof cybil_text);s.textmatch=txt&&!memcmp(txt,cybil_text,sizeof cybil_text);
 uint32_t pr=r32(0x0203dd4c);unsigned count=0;while(pr&&count++<16){if(!guest(pr,48)||(pr&3)){s.activeprinters=255;break;}unsigned bits=r8(pr+0x23);if(bits&0x40){s.activeprinters++;if((bits&0xc0)==0xc0&&!r8(pr+4)&&!r8(pr+8)&&!r32(pr+0x1c)){s.printervalid=1;s.printer=pr;s.pchar=r32(pr);s.pstate=r8(pr+0x24);s.pprompt=s.pchar>FIELD_TEXT&&s.pchar<FIELD_TEXT_END?r8(s.pchar-1):0;}}pr=r32(pr+0x2c);}if(pr)s.activeprinters=255;
 for(unsigned j=0;j<16;j++){uint32_t t=0x03005b34+j*40;if(r8(t+4)){uint32_t f=r32(t);if(f==0x080c53d9u||f==0x080c5441u)s.transition=1;if(f==0x082620c1u)s.starttask=1;if(f==0x08169d65u){s.drawcount++;s.drawstate=r16(t+8);s.slide=r16(t+24);}if(f==0x0824f999u||f==0x0824fb11u||f==0x0824fa4du||f==0x0824f65du||f==0x08171109u)s.choice=1;}}

 return s;
}
/* Disposable manual menu and field controls only. No writes to guest RAM,
 * no route replay, no forced battle choices. Stop at any battle. */
static unsigned species(unsigned i){return r16(0x020390f8+96*i+32)&2047;}
static void snap(void){Sample s=sample();writefile("setup-screen.rgba",pixels,240*160*4);printf("S %lu cb %08x cb1 %08x counter %u in %u fade %u map %u,%u xy %d,%d party %u menu %08x savecb %08x action %u cursor %u",frame,s.cb,s.cb1,s.counter,s.in,s.fading,s.mapg,s.mapn,s.x,s.y,s.party,s.menu,s.savecb,s.action,s.cursor);for(unsigned i=0;i<6;i++)printf(" %u",species(i));puts("");fflush(stdout);}
static bool allow(unsigned k){Sample s=sample();return !s.in&&!s.transition&&!s.fading&&(k==1||k==2||k==4||k==8||k==16||k==32||k==64||k==128||k==256||k==512);}
static void tick(unsigned k){setkeys(core,k);uint32_t old=u32(board()+0x14d8);runframe(core);setkeys(core,0);if(u32(board()+0x14d8)!=old+1)die("frame delta");frame++;Sample s=sample();if(s.in||s.transition){snap();die("battle hold");}if(s.counter&&s.counter!=104&&s.counter!=105&&s.counter!=106)die("unexpected counter");}
static void hook(void*c){if(c!=core)die("core identity");pixels=calloc(240*160,4);unsigned char*r=(unsigned char*)c+0x1678;*(unsigned char**)(r+0x110)=pixels;*(int*)(r+0x118)=240;void(*assoc)(void*,void*)=dlsym(RTLD_DEFAULT,"GBAVideoAssociateRenderer");if(!assoc)die("renderer");assoc(board()+0xc90,r);bool(*load)(void*,const char*,bool)=dlsym(RTLD_DEFAULT,"mCoreLoadSaveFile");if(!load||!load(c,sav,true))die("load");void*p=NULL;size_t n=clone(c,&p);unsigned char original[131072];FILE*f=fopen(sav,"rb");if(!f||fread(original,1,sizeof original,f)!=sizeof original||fclose(f)||n!=sizeof original||memcmp(p,original,n))die("initial flash differs");free(p);puts("Native temporary flash clone matched");tick(0);snap();char line[128];while(fgets(line,sizeof line,stdin)){unsigned n,k;char extra;if(!strcmp(line,"quit\n"))_exit(0);if(!strcmp(line,"export\n")){Sample s=sample();if(!s.valid||s.in||s.transition||s.fading||s.cb!=FIELD||s.cb1!=FIELD1||s.counter<105||s.party!=6||s.locked||s.menu||s.savecb)die("export scope");void*a=NULL,*b=NULL;size_t an=clone(c,&a),bn=clone(c,&b);if(an!=131072||bn!=an||!a||!b||memcmp(a,b,an))die("clone");writefile("healer-export.sav",a,an);free(a);free(b);puts("Native flash exported");snap();continue;}if(sscanf(line,"%u %u %c",&n,&k,&extra)!=2||!n||n>600||(k&&(n>32||!allow(k))))die("command scope");printf("INPUT %lu %u %u\n",frame,n,k);for(unsigned i=0;i<n;i++)tick(k);snap();}die("stdin");}
static int ph(struct dl_phdr_info*p,size_t n,void*u){if(!p->dlpi_name||!p->dlpi_name[0]){base=p->dlpi_addr;return 1;}return 0;}
#ifndef SG_BRIDGE_UNIT_TEST
__attribute__((constructor))
#endif
static void init(void){
#ifndef SG_BRIDGE_UNIT_TEST
 const char*auth=getenv("SG_PATCH58_HEALER_SETUP_AUTHORIZED");if(!auth||strcmp(auth,"yes"))die("setup authorization");
#endif
 dl_iterate_phdr(ph,NULL);rom=getenv("TEST_ROM");sav=getenv("TEST_SAVE");if(!rom||!sav)die("paths");}
__attribute__((noinline))int open(const char*p,int flags,...){mode_t mode=0;bool has=(flags&O_CREAT)||((flags&O_TMPFILE)==O_TMPFILE);if(has){va_list ap;va_start(ap,flags);mode=va_arg(ap,int);va_end(ap);}if(!realopen)realopen=dlsym(RTLD_NEXT,"open");int fd=has?realopen(p,flags,mode):realopen(p,flags);if(rom&&!strcmp(p,rom)&&(uintptr_t)__builtin_return_address(0)==base+0x86f89){if(fd<0||(flags&O_ACCMODE)!=O_RDONLY)die("rom open");if(++opens==2){core=*(void**)(base+0x173e48);if(!core)die("core missing");uintptr_t*w=core;if(w[0x13e0/8]!=base+0x66570||w[0x13d8/8]!=base+0x66580||w[0x1408/8]!=base+0x66510||w[0x1520/8]!=base+0x673a0||w[0x1398/8]!=base+0x65dd0)die("ABI mismatch");runframe=(void*)w[0x13d8/8];setkeys=(void*)w[0x1408/8];clone=(void*)w[0x1520/8];w[0x13e0/8]=(uintptr_t)hook;}}return fd;}
