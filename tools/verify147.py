#!/usr/bin/env python3
"""Audit exact Patch147 natural trainer evidence; read-only, no emulation or guest writes."""
import hashlib, json, sys
from pathlib import Path
ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent
RUN=ROOT/'run147'; RELOAD=ROOT/'reload147'
sys.path.insert(0,str(RUN))
from tactical_audit32 import decode,u16
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(RUN/'test.sav')=='48cbfed85d8889c089879c035948262d1e33825387c0214bd62720cce8bafe37'
assert sha(RUN/'export.sav')==sha(RELOAD/'test.sav')=='8a0e27d2287be1578e9656ea4b19896ce10a1e291cadee6ddd9af0f97a0da0df'
a=json.loads((RUN/'audit147.json').read_text())
lines=(RUN/'session.log').read_text().splitlines()
frames=[decode(s) for s in lines if s.startswith('X32 ')]; f={s['frame']:s for s in frames}
assert len(frames)==len(f)==8030 and len(a['responses'])==14 and len(a['pp_debits'])==12
assert all(not any(f[r['frame']]['keys']) for r in a['responses'])
gaps=[(x['frame'],y['frame']) for x,y in zip(frames,frames[1:]) if y['frame']!=x['frame']+1]
assert gaps==[(4732,5089),(9920,10235)]
keys=[s['frame'] for s in frames if any(s['keys'])]; assert keys==[8633,9477,9779]
assert all(f[n]['exec']==0 and not any(abs(n-r['frame'])<=1 for r in a['responses']) for n in keys)
hp=lambda n,b:u16(f[n]['mons'][b],42)
assert hp(3007,3)==0 and hp(3101,1)==102
assert (f[3101]['attacker'],f[3101]['target'],f[3101]['current'])==(2,3,742)
assert (f[3104]['attacker'],f[3104]['target'],f[3104]['current'])==(2,1,742)
assert f[3104]['mons'][2][37]==10 and f[3105]['mons'][2][37]==9 and hp(3171,1)==0
assert (hp(3797,2),hp(3897,2),hp(3944,2))==(120,261,283)
assert hp(4339,0)==0
assert next(s['frame'] for s in frames if s['outcome']==1)==10692
assert any('G 11076 ' in s and 'in 0 transition 0 lock 0' in s and 'outcome 1 trainer 445 flag 1' in s for s in lines)
assert any('G 11884 ' in s and 'counter 140 party 6' in s and 'outcome 1 trainer 445 flag 1' in s for s in lines)
x=json.loads((RUN/'preflight139.json').read_text()); y=json.loads((RUN/'preflight147.json').read_text())
assert x['verdict']==y['verdict']=='structural_pass'
old=next(b for b in x['banks'] if b['counter']==139); new=next(b for b in y['banks'] if b['counter']==140)
assert old==next(b for b in y['banks'] if b['counter']==139)
for k in ('box_record_sha256','fusion_records_sha256'):assert old[k]==new[k]
reload=(RELOAD/'session.log').read_text()
assert any(s.startswith('G 1386 ') and 'in 0 transition 0 lock 0' in s and 'map 0,32 xy 25,24' in s and 'counter 140 party 6' in s for s in reload.splitlines())
assert any(s.startswith('G 1507 ') and 'in 0' in s and 'trainer 445 flag 1' in s for s in reload.splitlines())
assert any(s.startswith('G 1628 ') and 'in 0 transition 0 lock 0' in s and 'trainer 445 flag 1' in s for s in reload.splitlines())
assert not (RUN/'error.log').stat().st_size and not (RELOAD/'error.log').stat().st_size
print(json.dumps({'status':'PASS','samples':len(frames),'automatic_responses':14,'matched_pp':12,'party_menu_gaps':gaps,'dialogue_key_frames':keys,'native_retarget':[3007,3101,3104,3105,3171],'heal_hp':[120,261,283],'victory':10692,'field':11076,'counter':140,'reload':1386,'trainer_flag_persisted':True,'old_bank_and_pc_fusion_hashes_equal':True,'note':'No critical-hit or voluntary-switch witness; two faint replacements were manual. No new game binary.'},indent=2))
