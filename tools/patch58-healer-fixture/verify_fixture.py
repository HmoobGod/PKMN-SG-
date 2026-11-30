"""Read-only proof of authorized native storage exchange and move learning."""
import save_preflight as s,struct,json
from pathlib import Path
old=Path('test.sav').read_bytes();new=Path('healer-export.sav').read_bytes()
assert s.sha(old)=='545fb99f7b7a97d2c90e5d4764cc292d8317d73c9b323148f2ce3e7135d1ab02'
assert s.inspect(old)['verdict']==s.inspect(new)['verdict']=='structural_pass'
assert s.inspect(new)['selected_bank']==1 and s.inspect(new)['banks'][1]['counter']==105
assert old[:14*4096]==new[:14*4096] and old[28*4096:29*4096]==new[28*4096:29*4096] and old[30*4096:31*4096]==new[30*4096:31*4096]
def read(data,bank):
 p={s.footer(s.sector(data,i))[0]:s.sector(data,i) for i in range(bank*14,bank*14+14)};fmt,ext,aux=s.extension(data,bank,104+bank,p);assert fmt=='BX19';pc=b''.join(p[i][:s.DATA] for i in range(5,14));boxes=[pc[4+i*2280:4+(i+1)*2280] for i in range(15)];pc+=ext[:s.DATA]+p[4][s.TAIL:s.TAIL+1944];boxes.extend([pc[34744:37024],pc[37044:39324],pc[39324:41604],aux[12:2292]]);records=[b[i:i+76] for b in boxes for i in range(0,2280,76)];sb=b''.join(p[i][:s.LENS[i]] for i in range(1,5));party=[sb[0x238+96*i:0x238+96*(i+1)] for i in range(6)];return p,sb,records,party
op,osb,ob,ot=read(old,0);np,nsb,nb,nt=read(new,1)
changed=[i for i,(a,b) in enumerate(zip(ob,nb)) if a!=b];assert len(ob)==len(nb)==570 and changed==[69] and nb[69]==ot[5][:76]
assert all(nt[i]==ot[j] for i,j in [(1,1),(2,2),(3,3),(4,4),(5,0)])
diff=[i for i,(a,b) in enumerate(zip(ob[69],nt[0][:76])) if a!=b];assert set(diff)=={36,37,38,43,44,45,52}
assert s.u16(nt[0],32)&2047==80 and nt[0][80]==51 and s.u32(nt[0],36)&0xffffff==132651
assert s.u16(nt[0],82)==s.u16(nt[0],84)==164 and s.u32(nt[0],76)==0
assert [s.u16(nt[0],44+2*i)&2047 for i in range(4)]==[505,57,303,94]
assert [nt[0][52+i]&127 for i in range(4)]==[10,15,5,10]
assert s.inspect(old)['banks'][0]['fusion_records_sha256']==s.inspect(new)['banks'][1]['fusion_records_sha256']
# Raw bag item IDs in the 150-slot native items pocket. Native save rekeys quantities.
assert all(s.u16(nsb,i) not in (102,106) for i in range(0x548,0x548+150*4,4))
party=[dict(species=s.u16(p,32)&2047,level=p[80],hp=s.u16(p,82),max_hp=s.u16(p,84),moves=[s.u16(p,44+2*i)&2047 for i in range(4)],pp=[p[52+i]&127 for i in range(4)],sha256=s.sha(p)) for p in nt]
result=dict(verdict='PASS',old_sha=s.sha(old),new_sha=s.sha(new),old_bank104_byte_identical=True,pc_records_unchanged=569,pc_record_69_exact_Hariyama=True,other_five_party_records_exact=True,slowbro_changed_box_record_offsets=diff,candies_removed=True,party=party,location=[9,0,11,2],counter=105)
Path('fixture-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
