"""Read-only fixture preflight for the exact accepted Patch297 lab ROM.
Native SGLabValidMon limits decoded from the pinned ARM instructions.
This is not a learnset validator or a guarantee of battle entry. Never
substitute an ability, edit a config, or alter combat/production state.
"""
import hashlib,json,struct,sys
from pathlib import Path

ROM_SHA='56f971c5598902008beedbadeee277a9bb1cc60da1138de00c4becd02b78f098'
TABLE_OFFSET=0x83ea68
TABLE_SIZE=0x6bf08
TABLE_SHA='6bb870ee5bf2a3b2d9993169d7fa9c59568e74d2b11369d1062e59130b135784'
VALID_MON_SHA='8d5db3e5227117cae2061e422a6fbea1928626dc4e4893c4f590264731e7f90b'
VALID_SHA='cd8956f083024d7a8868aa9a5c9072deae1f79af4eb0b5234a1379981d53771d'
sha=lambda b:hashlib.sha256(b).hexdigest()

def check_rom(rom):
    if (sha(rom)!=ROM_SHA or sha(rom[TABLE_OFFSET:TABLE_OFFSET+TABLE_SIZE])!=TABLE_SHA
        or sha(rom[0x8d674:0x8d708])!=VALID_MON_SHA or sha(rom[0x8d708:0x8d7a8])!=VALID_SHA):
        raise ValueError('unrecognized native laboratory profile; repin before use')

def preflight(rom,config):
    check_rom(rom)
    issues=[]; mons=[]
    if type(config.get('seed')) is not int or not 0<=config['seed']<=0xffffffff:issues.append('invalid seed')
    if config.get('trainer')!=430 or config.get('doubles')!=1:issues.append('unverified host context')
    for side in ('player','enemy'):
        team=config.get(side)
        if not isinstance(team,list) or not 2<=len(team)<=6:
            issues.append(side+': invalid team size');continue
        for i,m in enumerate(team):
            loc=f'{side}[{i}]'; keys=('species','level','ability_slot','item','hp_percent','status')
            if not isinstance(m,dict) or any(type(m.get(k)) is not int for k in keys):
                issues.append(loc+': noninteger or missing field');continue
            sp,lv,slot,item,hp,st=(m[k] for k in keys)
            if not 1<=sp<=0x629:issues.append(loc+': species outside native range')
            if not 1<=lv<=100:issues.append(loc+': level outside native range')
            if not 0<=slot<=2:issues.append(loc+': ability slot outside native range')
            if 1<=sp<=0x629 and 0<=slot<=2:
                abilities=struct.unpack_from('<3H',rom,TABLE_OFFSET+280*sp+24)
                mons.append(dict(location=loc,species=sp,slot=slot,abilities=list(abilities),selected_ability=abilities[slot]))
                if not abilities[slot]:issues.append(loc+': empty native ability slot')
            if not 0<=item<=0x3a1:issues.append(loc+': item outside native range')
            if not 1<=hp<=100:issues.append(loc+': HP percentage outside native range')
            if st not in (0,1,2,3,4,5,6,7,8,16,32,64,128,4096):issues.append(loc+': status outside existing host allowlist')
            moves=m.get('moves')
            if not isinstance(moves,list) or not 1<=len(moves)<=4 or any(type(v) is not int or not 1<=v<=0x350 for v in moves):
                issues.append(loc+': move outside native lab range or invalid count')
    return dict(static_pass=not issues,issues=issues,mons=mons)

if __name__=='__main__':
    rom=Path(sys.argv[1]).read_bytes();results={str(p):preflight(rom,json.loads(Path(p).read_text())) for p in sys.argv[2:]}
    print(json.dumps(results,indent=2));sys.exit(0 if results and all(v['static_pass'] for v in results.values()) else 1)
