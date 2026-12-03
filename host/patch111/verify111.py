"""Read-only verifier for native Patch111 reward checkpoints. No save edits."""
from save_preflight import *
import sys

def unpack(data):
 a=inspect(data);assert a['verdict']=='structural_pass';b=a['selected_bank'];p={footer(sector(data,n))[0]:sector(data,n) for n in range(b*14,b*14+14)}
 sb=b''.join(p[i][:LENS[i]] for i in range(1,5));pc=b''.join(p[i][:DATA] for i in range(5,14));ext=sector(data,30+b);aux=sector(data,28+b)
 boxes=[pc[4+i*2280:4+(i+1)*2280] for i in range(15)];pc+=ext[:DATA]+p[4][TAIL:TAIL+1944];boxes.extend([pc[34744:37024],pc[37044:39324],pc[39324:41604],aux[12:2292]])
 return a,b,sb,[x[i:i+76] for x in boxes for i in range(0,2280,76)]
def check_previous(old,new,b):
 for start,end in [(b*14,(b+1)*14),(28+b,29+b),(30+b,31+b)]:assert old[start*4096:end*4096]==new[start*4096:end*4096]
files=[Path(x).read_bytes() for x in sys.argv[1:4]]; a,b,c=[unpack(d) for d in files]
assert [x[0]['banks'][x[1]]['counter'] for x in (a,b,c)]==[121,122,123]
check_previous(files[0],files[1],a[1]);check_previous(files[1],files[2],b[1])
for x in (b,c):
 sb=x[2];flag=lambda f:bool(sb[0x1898+f//8]&(1<<(f%8)));var=lambda v:u16(sb,2*(v-0x325f));assert var(0x405f)==4 and var(0x4090)==8 and var(0x4080)==0 and all(flag(0x500+1164+7+i) for i in range(8))
 assert all(flag(f) for f in [0x657,0x64d,0x86f,0x3d5,0xa46,0xa47,0xa48,0xa49,0x53a,0x649,0x6ec,0x700,0x71d,0x4f7]) and not flag(0x6d6)
 assert x[0]['banks'][x[1]]['party']==a[0]['banks'][a[1]]['party'] and x[0]['banks'][x[1]]['fusion_records_sha256']==a[0]['banks'][a[1]]['fusion_records_sha256']
 assert u16(sb,0xae0)==583 and u16(sb,0x8e0)==0 and u16(sb,0xae2)^u16(sb,0x8e2)==1
assert u16(a[2],0xae0)==0
assert a[3]==b[3];diff=[i for i,(x,y) in enumerate(zip(b[3],c[3])) if x!=y];assert diff==[52] and not any(b[3][52]);x=c[3][52];assert u16(x,32)&2047==147; moves=[u16(x,44+2*i)&2047 for i in range(4)];assert moves[:2]==[245,460];sv=(u32(x,0)^u32(x,4));sv=(sv&65535)^(sv>>16);assert sv>=512 and u16(x,30)&0x4000;assert u16(x,70)&127==15 and u32(x,36)&0xffffff==4218
assert not (b[2][0x1898+0x317//8]&(1<<(0x317%8))) and c[2][0x1898+0x317//8]&(1<<(0x317%8))
print(json.dumps({'sha256':[sha(d) for d in files],'counter':[121,122,123],'all_badges':True,'state':4,'dragon_claw_tm_item':583,'tm_quantity':1,'gift_flag':True,'gift':{'species':147,'box':2,'slot':23,'met_level':15,'exp':4218,'moves':moves,'shiny':True,'record_sha256':sha(x)},'unchanged_other_pc_records':569,'party_exact':True,'fusion_exact':True,'previous_banks_exact':True},indent=2))
