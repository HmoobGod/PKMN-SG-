"""Read-only preparation and cooperative target evidence. Not a scorer branch witness.
Place next to the matching native/ folder with its repinned tactical_audit32.py.
"""
from pathlib import Path
import argparse, json, hashlib, sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'native'))
import tactical_audit32 as ta

def preparation(field,rom):
    p=bytes.fromhex(field['party_hex']); assert len(p)==576
    assert hashlib.sha256(p).hexdigest()==field['party_sha']
    out=[]
    for i in range(6):
        rec=p[i*96:(i+1)*96]; species=ta.u16(rec,32)&2047; hp=ta.u16(rec,82); mh=ta.u16(rec,84)
        bonus=rec[42]; moves=[]
        for j in range(4):
            move=ta.u16(rec,44+2*j)&2047; assert 0<move<ta.MOVE_COUNT
            pp=rec[52+j]&127; base=rom[ta.MOVE_BASE+ta.MOVE_SIZE*move+14]; maxpp=base+base*20*((bonus>>(2*j))&3)//100
            moves.append(dict(move=move,pp=pp,maxpp=maxpp))
        assert hp==mh and hp>0 and not ta.u32(rec,76) and all(m['pp']==m['maxpp'] for m in moves)
        out.append(dict(species=species,hp=hp,maxhp=mh,moves=moves))
    return dict(counter=field['counter'],party_sha=field['party_sha'],party=out,full_hp=6,full_pp=24)

def targeting(lines,rom):
    report=ta.audit(lines,rom); byframe={r['frame']:r for r in report['responses']}; contexts=[]
    for line in lines:
        if not line.startswith('X32 '):continue
        f=int(line.split(' ',2)[1]); r=byframe.get(f)
        if not r or not r.get('prior_partner'):continue
        s=ta.decode(line); partner=r['prior_partner']; target=partner['target']; other=target^2
        if target not in (1,3) or not ta.alive(s,other) or not ta.alive(s,target):continue
        hp=ta.u16(s['mons'][target],42); hp_other=ta.u16(s['mons'][other],42); accuracy=ta.u16(rom,ta.MOVE_BASE+ta.MOVE_SIZE*partner['move']+12)&127
        contexts.append(dict(frame=f,turn=s['turn'],prior_actor=partner['actor'],prior_move=partner['move'],prior_target=target,prior_base_accuracy=accuracy,prior_target_hp=hp,prior_target_maxhp=ta.u16(s['mons'][target],46),other_foe_hp=hp_other,actor=r['actor'],move=r['move'],target=r['target'],same_target=r['target']==target))
    return dict(samples=report['samples'],gaps=report['gaps'],nonneutral_samples=report['nonneutral_samples'],responses=len(report['responses']),matched_pp=len(report['pp_debits']),contexts=contexts,limitations='Base accuracy only; no modeled effective accuracy, low-roll estimate, action-order proof or scorer-branch witness. A changed target is not by itself causal evidence.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('rom',type=Path);p.add_argument('field',type=Path);p.add_argument('--trace',type=Path);a=p.parse_args();rom=a.rom.read_bytes();assert hashlib.sha256(rom).hexdigest()==ta.ROM_SHA
    out={'preparation':preparation(json.loads(a.field.read_text()),rom)}
    if a.trace:out['targeting']=targeting(a.trace.read_text().splitlines(),rom)
    print(json.dumps(out,indent=2))
