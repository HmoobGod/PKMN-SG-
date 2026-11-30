#define SG_BRIDGE_UNIT_TEST
#include "healer_bridge.c"
#include <assert.h>
/* Synthetic host memory only. Never opens or modifies a game/save. */
static unsigned char c[64], b[0x100], ew[0x40000], iw[0x8000];
static unsigned checks;
static void put32(uint32_t a,uint32_t x){memcpy((void*)guest(a,4),&x,4);}
static void put8(uint32_t a,unsigned x){*(unsigned char*)guest(a,1)=x;}
static void put16(uint32_t a,unsigned x){uint16_t y=x;memcpy((void*)guest(a,2),&y,2);}
static void baseline(void){memset(ew,0,sizeof ew);memset(iw,0,sizeof iw);core=c;*(void**)(c+8)=b;*(void**)(b+0x28)=ew;*(void**)(b+0x30)=iw;put8(0x30059f9,2);put32(0x2001ab4,WILD);put32(0x30055c8,WILD_END);put32(0x3005af4,113);put8(0x2038eb1,6);put8(0x2001ab8,2);put32(0x2001c6c,0x2010000);put16(0x2001ecc+42,120);put16(0x2001ecc+46,164);run_confirmed=1;failure_ack=success_ack=0;failure_age=success_age=80;last_key=0;}
static void keys(unsigned mask){for(unsigned k=1;k<1024;k++){bool expected=k==mask;assert(allow(k)==expected);checks++;}}
static void failure(void){baseline();put32(0x2001d2c,1);put8(0x2010010,15);put16(0x2010012,264);put32(0x3002e44,0x0806a76d);put32(0x3002e64,0x08096461);put8(0x2001bd4,5);put32(0x2001b40,0x082ea32c);memcpy(ew+0x216c,failed264,sizeof failed264);}
static void success(void){baseline();put8(0x2001b3e,4);put32(0x2001d2c,1);put8(0x2010010,15);put16(0x2010012,213);put32(0x3002e44,0x0806a76d);put32(0x3002e64,0x0808f425);put8(0x2001bd4,5);put32(0x2001b40,0x082ea318);memcpy(ew+0x216c,success213,sizeof success213);}
int main(void){failure();keys(1);failure_age=79;keys(0);failure();failure_ack=1;keys(0);failure();put8(0x200216c,0);keys(0);failure();put32(0x2001b40,0x082ea32d);keys(0);failure();put16(0x2010012,213);keys(0);failure();put32(0x3005af4,112);keys(0);failure();put32(0x2001ab4,13);keys(0);failure();put32(0x30055c8,TRAINER_END);keys(0);failure();put32(0x20385b8,0x80000000);keys(0);success();keys(1);success_age=79;keys(0);success();success_ack=1;keys(0);success();run_confirmed=0;keys(0);success();put32(0x2001b40,0x082ea32c);keys(0);success();put8(0x200216c,0);keys(0);success();put8(0x2001b3e,1);keys(0);
 baseline();put32(0x3002e44,0x08061cc5);put32(0x3002e64,0x08093f49);keys(2);assert(neutral_hold());checks++;last_key=2;assert(!neutral_hold());checks++;put8(0x2001bd4,2);put8(0x2010010,17);keys(2);last_key=0;assert(neutral_hold());checks++;
 baseline();put32(0x2001d2c,1);put8(0x2010010,19);put32(0x3002e44,0x080647dd);put32(0x3002e64,0x08093f49);put8(0x2001bd4,3);failure_ack=1;keys(2);assert(neutral_hold());checks++;failure_ack=0;keys(0);failure_ack=1;put16(0x2001ecc+42,164);keys(0);put16(0x2001ecc+42,0);keys(0);put16(0x2001ecc+42,120);put32(0x2001ab4,13);keys(0);
 baseline();put32(0x2001d2c,1);put8(0x2010010,17);put32(0x3002e44,0x08065781);put8(0x2001e50,3);keys(1);printf("PASS %u exact setup guard checks (synthetic host RAM only)\n",checks);return 0;}
