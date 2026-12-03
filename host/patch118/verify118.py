"""Read-only native checkpoint continuity and rewards verification."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'run'))
from save_preflight import inspect,footer,sector,LENS,u16,sha

def unpack(d):
 a=inspect(d);assert a['verdict']=='structural_pass';b=a['selected_bank'];p={footer(sector(d,n))[0]:sector(d,n) for n in range(b*14,b*14+14)};return a,b,b''.join(p[i][:LENS[i]] for i in range(1,5)),p[0],a['banks'][b]
def flag(sb,f):return bool(sb[0x1898+f//8]&(1<<(f%8)))
def var(sb,v):return u16(sb,2*(v-0x325f))
files=[Path(p).read_bytes() for p in sys.argv[1:]];assert len(files)==4
r=[unpack(d) for d in files];assert [x[4]['counter'] for x in r]==[134,135,136,137]
assert [(x[4]['map'],x[4]['position']) for x in r]==[([0,33],[45,22]),([0,33],[77,18]),([0,33],[83,18]),([0,31],[0,62])]
parties=[]
for i,(a,b,sb,sb2,bank) in enumerate(r):
 assert [var(sb,v) for v in (0x4052,0x4055,0x4056,0x406f,0x4072,0x4090)]==[9,3,3,1,8,8]
 assert var(sb,0x405f)==5 and var(sb,0x4080)==0 and all(flag(sb,0x500+1164+7+j) for j in range(8))
 assert flag(sb,0x317) and not flag(sb,0x6d6) and not flag(sb,0x91) and flag(sb,0x2af) and flag(sb,0x93e)
 assert all(flag(sb,f) for f in [0x657,0x64d,0x86f,0x3d5,0xa46,0xa47,0xa48,0xa49,0x53a,0x649,0x6ec,0x700,0x71d,0x4f7]+[0x500+t for t in [18,216,498,2,47,74]])
 assert flag(sb,0x500+348) and flag(sb,0x500+235)==(i>=2)
 assert bank['box_record_sha256']==r[0][4]['box_record_sha256'] and bank['fusion_records_sha256']==r[0][4]['fusion_records_sha256']
 key=u16(sb2,0xb4)
 for off,item in [(0x974,4),(0x9dc,583),(0xbf0,919),(0x8e0,885)]:assert u16(sb,off)==item and u16(sb,off+2)^key==1
 party=[]
 for j,q in enumerate(bank['party']):
  p=sb[0x238+j*96:0x238+(j+1)*96];assert q['status']==0 and q['hp']==q['max_hp'] and sha(p)==q['record_sha256'];party.append({'species':q['species'],'level':q['level'],'exp':q['exp'],'hp':q['hp'],'moves':[u16(p,44+2*k)&2047 for k in range(4)],'pp':list(p[52:56])})
 assert len(party)==6;parties.append(party)
 if i:
  prev=r[i-1][1]
  for start,end in [(prev*14,(prev+1)*14),(28+prev,29+prev),(30+prev,31+prev)]:assert files[i][start*4096:end*4096]==files[i-1][start*4096:end*4096]
for pre,post in zip(parties[0],parties[-1]):assert pre['species']==post['species'] and pre['moves']==post['moves'] and pre['pp']==post['pp'] and post['exp']>pre['exp']
assert [[p['level'] for p in party] for party in parties]==[[67,67,68,68,67,68],[68,67,69,69,67,69],[70,69,70,70,70,70],[70,69,70,70,70,70]]
for pre,post in zip(parties,parties[1:]):
 for a,b in zip(pre,post): assert a['species']==b['species'] and a['moves']==b['moves'] and a['pp']==b['pp'] and b['exp']>=a['exp']
print(json.dumps({'counters':[134,135,136,137],'sha256':[sha(d) for d in files],'all_badges':True,'kimono_flags':True,'megan_defeated':True,'blake_defeated':True,'lugia_state':3,'lugia_caught':False,'master_ball_quantity':1,'tidal_bell_quantity':1,'dragon_claw_quantity':1,'bondstone_quantity':1,'prior_bank_exact':True,'all_pc_fusion_exact':True,'party':parties[-1]},indent=2))
