"""Verify native Kimono gauntlet save chain and retained rewards, read-only."""
import sys,json
from pathlib import Path
from save_preflight import inspect,footer,sector,LENS,u16,sha

def unpack(d):
 a=inspect(d);assert a['verdict']=='structural_pass';b=a['selected_bank'];p={footer(sector(d,n))[0]:sector(d,n) for n in range(b*14,b*14+14)};sb=b''.join(p[i][:LENS[i]] for i in range(1,5));return a,b,sb,p[0],a['banks'][b]
def flag(sb,f):return bool(sb[0x1898+f//8]&(1<<(f%8)))
def var(sb,v):return u16(sb,2*(v-0x325f))
files=[Path(p).read_bytes() for p in sys.argv[1:]];assert len(files)==3
r=[unpack(d) for d in files];assert [x[4]['counter'] for x in r]==[126,127,128]
assert [(x[4]['map'],x[4]['position']) for x in r]==[([1,0],[6,4]),([6,2],[10,4]),([6,2],[10,4])]
vs=[0x4052,0x4055,0x4056,0x406f,0x4072];assert [[var(x[2],v) for v in vs] for x in r]==[[8,0,0,1,4],[8,0,0,1,6],[9,2,3,1,7]]
kimono=[18,216,498,2,47]; parties=[]
for i,(a,b,sb,sb2,bank) in enumerate(r):
 assert var(sb,0x405f)==5 and var(sb,0x4090)==8 and var(sb,0x4080)==0 and all(flag(sb,0x500+1164+7+j) for j in range(8))
 assert flag(sb,0x317) and not flag(sb,0x6d6) and all(flag(sb,f) for f in [0x657,0x64d,0x86f,0x3d5,0xa46,0xa47,0xa48,0xa49,0x53a,0x649,0x6ec,0x700,0x71d,0x4f7]);assert [flag(sb,0x500+t) for t in kimono]==[i==2]*5
 assert bank['box_record_sha256']==r[0][4]['box_record_sha256'] and bank['fusion_records_sha256']==r[0][4]['fusion_records_sha256']
 # The former empty bag slot 0x8e0 now holds Tidal Bell; use a still-empty slot and compiled saveblock2 key.
 key=u16(sb2,0xb4);assert u16(sb,0x8e4)==0 and u16(sb,0x8e6)==key
 for off,item in [(0x974,4),(0xae0,583),(0xbf0,919)]:assert u16(sb,off)==item and u16(sb,off+2)^key==1
 assert (u16(sb,0x8e0),u16(sb,0x8e2)^key)==((885,1) if i==2 else (0,0))
 party=[]
 for j,q in enumerate(bank['party']):
  p=sb[0x238+j*96:0x238+(j+1)*96];assert q['hp']==q['max_hp'] and q['status']==0 and sha(p)==q['record_sha256'];party.append({'species':q['species'],'level':q['level'],'exp':q['exp'],'moves':[u16(p,44+2*k)&2047 for k in range(4)],'pp':list(p[52:56])})
 assert len(party)==6;parties.append(party)
 if i:
  prev=r[i-1][1]
  for start,end in [(prev*14,(prev+1)*14),(28+prev,29+prev),(30+prev,31+prev)]:assert files[i][start*4096:end*4096]==files[i-1][start*4096:end*4096]
assert [p['level'] for p in parties[0]]==[58]*6 and [p['level'] for p in parties[1]]==[58]*6 and [p['level'] for p in parties[2]]==[61,62,62,62,62,62]
assert [p['species'] for p in parties[0]]==[p['species'] for p in parties[2]]
for pre,post in zip(parties[1],parties[2]):assert pre['moves']==post['moves'] and pre['pp']==post['pp'] and post['exp']>pre['exp']
print(json.dumps({'counters':[126,127,128],'sha256':[sha(d) for d in files],'all_badges':True,'all_kimono_defeated':True,'theater_state':7,'lab_state':9,'lugia_state':2,'hooh_state':3,'tidal_bell_quantity':1,'dragon_claw_quantity':1,'bondstone_quantity':1,'master_ball_quantity':1,'all_pc_fusion_exact':True,'prior_banks_exact':True,'party':parties[2]},indent=2))
