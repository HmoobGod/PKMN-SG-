"""Read-only full initial party audit for X32/P84/E125 linked fixture logs."""
import json,struct,sys
from pathlib import Path

def read_party(b,team):
    assert len(b)==576
    u16=lambda p,o:struct.unpack_from('<H',p,o)[0]
    u32=lambda p,o:struct.unpack_from('<I',p,o)[0]
    records=[]
    for i,m in enumerate(team):
        p=b[96*i:96*(i+1)]; hp=u16(p,82);maxhp=u16(p,84)
        got=dict(species=u16(p,32)&2047,level=p[80],ability_slot=(u16(p,50)>>12)&3,item=u16(p,34)&1023,status=u32(p,76),moves=[u16(p,k)&2047 for k in (44,46,48,50)])
        want={k:m[k] for k in got};want['moves']=m['moves']+[0]*(4-len(m['moves']))
        assert got==want,(i,got,want)
        assert maxhp>0 and hp==max(1,maxhp*m['hp_percent']//100),(i,hp,maxhp,m['hp_percent'])
        records.append(dict(got,hp=hp,max_hp=maxhp))
    for i in range(len(team),6):assert not (u16(b,96*i+32)&2047),'extra party member'
    return records

def audit(path):
    cfg=json.loads((path/'scenario.json').read_text());rows={}
    for line in (path/'session.log').open():
        q=line.split();
        if q and q[0] in ('P84','E125'):rows.setdefault(int(q[1]),{})[q[0]]=bytes.fromhex(q[2])
        if q and q[0]=='X32' and len(rows)>20:break
    for f,r in rows.items():
        if set(r)=={'P84','E125'}:
            try:return dict(frame=f,player=read_party(r['P84'],cfg['player']),enemy=read_party(r['E125'],cfg['enemy']))
            except AssertionError:continue
    raise ValueError('no matching complete initial native roster')
if __name__=='__main__':
    for a in sys.argv[1:]:
        p=Path(a);r=audit(p);(p/'rosters.json').write_text(json.dumps(r,indent=2)+'\n');print(p.name,len(r['player']),len(r['enemy']),r['frame'])
