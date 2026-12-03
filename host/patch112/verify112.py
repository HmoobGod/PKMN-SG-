"""Offline verification of the certified native progression chain; never edits a save."""
import sys,json
from pathlib import Path
from save_preflight import inspect,footer,sector,LENS,u16

def unpack(d):
 a=inspect(d);assert a['verdict']=='structural_pass';b=a['selected_bank']; p={footer(sector(d,n))[0]:sector(d,n) for n in range(b*14,b*14+14)}; sb=b''.join(p[i][:LENS[i]] for i in range(1,5)); return a,b,sb,a['banks'][b]
def flag(sb,f):return bool(sb[0x1898+f//8]&(1<<(f%8)))
def var(sb,v):return u16(sb,2*(v-0x325f))
def item(sb,offset,id):return u16(sb,offset)==id and u16(sb,offset+2)^u16(sb,0x8e2)==1
files=[Path(p).read_bytes() for p in sys.argv[1:]];assert len(files)==4
records=[unpack(d) for d in files]; assert [x[3]['counter'] for x in records]==[123,124,125,126]
assert [(r[3]['map'],r[3]['position']) for r in records]==[([24,32],[6,10]),([24,31],[31,14]),([0,10],[26,13]),([1,0],[6,4])]
assert [var(r[2],0x405f) for r in records]==[4,4,5,5]
assert [var(r[2],0x4052) for r in records]==[6,6,7,8]
for i,r in enumerate(records):
 sb=r[2]; assert var(sb,0x4090)==8 and var(sb,0x4080)==0 and all(flag(sb,0x500+1164+7+j) for j in range(8)); assert flag(sb,0x317) and not flag(sb,0x6d6) and item(sb,0xae0,583)
 assert all(flag(sb,f) for f in [0x657,0x64d,0x86f,0x3d5,0xa46,0xa47,0xa48,0xa49,0x53a,0x649,0x6ec,0x700,0x71d,0x4f7]); assert r[3]['box_record_sha256']==records[0][3]['box_record_sha256'] and r[3]['fusion_records_sha256']==records[0][3]['fusion_records_sha256']; assert all(p['hp']==p['max_hp'] and p['status']==0 for p in r[3]['party'])
 if i:
  b=records[i-1][1]
  for start,end in [(b*14,(b+1)*14),(28+b,29+b),(30+b,31+b)]:assert files[i][start*4096:end*4096]==files[i-1][start*4096:end*4096]
assert not item(records[2][2],0x974,4) and not item(records[2][2],0xbf0,919)
assert item(records[3][2],0x974,4) and item(records[3][2],0xbf0,919)
assert records[2][3]['party']==records[3][3]['party']
print(json.dumps({'counters':[r[3]['counter'] for r in records],'sha256':[r[0]['sha256'] for r in records],'all_badges':True,'blackthorn_state':5,'lab_state':8,'gift_flag':True,'dragon_claw_quantity':1,'master_ball_quantity':1,'bondstone_quantity':1,'prior_banks_exact':True,'all_pc_fusion_exact':True,'all_party_hp_full':True,'darin_undefeated':True},indent=2))
