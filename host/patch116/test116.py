"""Compile the exact extracted setup horizon helper; host arithmetic, not native gameplay."""
import subprocess,sys,tempfile
from pathlib import Path
s=Path(sys.argv[1]).read_text(); start=s.index('static bool32 SGTacticalSetupHorizonSafe('); end=s.index('/* Bounded three-action setup payoff:',start);helper=s[start:end]
assert s.count('!SGTacticalSetupHorizonSafe(hp, incoming, SGTacticalNextPressure(battler, info->monTypes),')==1
assert s.index('/* Ordinary offensive setup must leave')>s.index('/* Dragon Dance can be useful outside')
pre='''#include <stdint.h>\n#include <stdio.h>\ntypedef uint32_t u32; typedef int bool32;\n#define FALSE 0\n'''
post=r'''
static unsigned long count;
static int oracle(u32 hp,u32 incoming,u32 next,u32 due,u32 pending){
 return hp>0 && incoming<65535 && next<65535 && incoming>=due && pending>=due && (uint64_t)incoming+next+pending-due<hp;
}
#define CHECK(h,i,n,d,p) do{count++; if(SGTacticalSetupHorizonSafe(h,i,n,d,p)!=oracle(h,i,n,d,p)){fprintf(stderr,"mismatch %u %u %u %u %u\n",h,i,n,d,p);return 1;}}while(0)
int main(void){
 for(u32 h=0;h<=240;h+=8)for(u32 i=0;i<=240;i+=12)for(u32 n=0;n<=240;n+=12)for(u32 d=0;d<=60;d+=15)for(u32 p=0;p<=90;p+=15){CHECK(h,i,n,d,p);}
 const u32 vals[]={0,1,2,65534,65535,65536,UINT32_MAX-1,UINT32_MAX};
 for(unsigned a=0;a<8;a++)for(unsigned b=0;b<8;b++)for(unsigned c=0;c<8;c++)for(unsigned d=0;d<8;d++)for(unsigned e=0;e<8;e++){CHECK(vals[a],vals[b],vals[c],vals[d],vals[e]);}
 CHECK(200,60,150,0,0);CHECK(200,60,90,20,50);CHECK(200,60,90,20,70);CHECK(200,60,90,20,69);
 printf("Exact extracted setup horizon: %lu assertions PASS\n",count);return 0;
}
'''
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'test.c').write_text(pre+helper+post);subprocess.run(['cc','-std=c11','-O2','-Wall','-Wextra','-Werror',str(p/'test.c'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
