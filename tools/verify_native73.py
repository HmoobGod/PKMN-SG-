import json
from pathlib import Path
import tactical_audit32 as a
rows=[a.decode(l) for l in Path('session.log').read_text().splitlines() if l.startswith('X32 ')];f={s['frame']:s for s in rows}
assert len(rows)==3442 and rows[0]['frame']==1502 and rows[-1]['frame']==4943
assert list(f)==list(range(1502,4944)) and not any(any(s['keys']) for s in rows)
report=a.audit(Path('session.log').read_text().splitlines(),Path('test.gba').read_bytes())
assert len(report['responses'])==len(report['pp_debits'])==10
for frame,actor,move,before,after in [(2065,0,113,30,29),(3290,2,355,5,4),(4774,2,115,20,19)]:
 assert any((e['frame'],e['actor'],e['move'],e['before'],e['after'])==(frame,actor,move,before,after) for e in report['pp_debits'])
assert f[2065]['side'][0]&2==0 and f[2066]['side'][0]&2==2 and (f[2066]['attacker'],f[2066]['current'])==(0,113)
assert f[4774]['side'][0]&1==0 and f[4775]['side'][0]&1==1 and (f[4775]['attacker'],f[4775]['current'])==(2,115)
assert a.u16(f[3306]['mons'][2],42)==153 and a.u16(f[3307]['mons'][2],42)==236 and (f[3307]['attacker'],f[3307]['current'],f[3307]['target'])==(2,355,2)
for t,b,old in [(2574,1,66),(3170,1,157),(4069,3,115)]:
 assert a.u16(f[t-1]['mons'][b],42)==old and a.u16(f[t]['mons'][b],42)==0 and f[t]['attacker']==0 and f[t]['current']==94
assert a.u16(f[4686]['mons'][0],42)==0 and a.u16(f[4685]['mons'][0],42)==17
assert f[4815]['turn']==5 and 'MANUAL_REPLACEMENT_HOLD 4943 battler 0' in Path('session.log').read_text()
assert f[4943]['outcome']==0
out=dict(verdict='PASS sampled native selection/PP/effects; not instruction-level causal or overall survival proof',samples=3442,range=[1502,4943],selections=10,pp_debits=10,light_screen=dict(selection=2032,pp=[30,29],side_before=0,side_after=2,effect_frame=2066),roost=dict(selection=3120,pp=[5,4],hp=[153,236],effect_frame=3307),reflect=dict(selection=4455,pp=[20,19],side_before=2,side_after=3,effect_frame=4775,after_gardevoir_faint=True),three_foe_KO_frames=[2574,3170,4069],gardevoir_hp_by_turn=[165,125,70,17,17,0],gardevoir_faint=4686,manual_replacement_hold=4943,corviknight_final_hp=a.u16(f[4943]['mons'][2],42),victory=False,levelup_proven=False)
print(json.dumps(out,indent=2));Path('native-verification.json').write_text(json.dumps(out,indent=2)+'\n')
