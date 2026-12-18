from pathlib import Path
import hashlib,subprocess,shutil,sys,json,os
P=Path(__file__).resolve().parent
root=P/'build/production'
sys.path.insert(0,str(P.parent/'readback/candidate/lab'))
from scenario import BOOT,CORE_SHA,SAVE_SHA,sha
assert sha((P/'build/lab/lab.gba').read_bytes())=='a0a8c05b06dd52f21749838bc53ce3cf6848224c60ff1ae12a5507c2caf9ffa0'
rom=(root/'production.gba').read_bytes()
nm=(root/'production.nm').read_text()
assert len(rom)==33554432 and rom[160:176]==b'POKEMON SG\0\0BPEE' and (sum(rom[160:190])+25)%256==0
assert 'SGLab' not in nm and all(k in nm for k in ['SG341DrainMode','SGReconstructionConsumeDoubleMoveRequest','SGTacticalRankWithPlanScores'])
save=(P.parent/'base/fixtures/disposable142.sav').read_bytes()
assert sha(save)==SAVE_SHA
d=P/sys.argv[1];d.mkdir()
for f in ('mgba-rom-test','bridge32.so'):shutil.copy2(root/'host'/f,d/f)
assert sha((d/'mgba-rom-test').read_bytes())==CORE_SHA
(d/'test.gba').write_bytes(rom);(d/'test.sav').write_bytes(save)
env=dict(os.environ,SG_PATCH105_NATIVE_TEST='yes',SG_PATCH97_DISPOSABLE_NATIVE_AUTHORIZED='yes',TEST_ROM=str(d/'test.gba'),TEST_SAVE=str(d/'test.sav'),LD_PRELOAD=str(d/'bridge32.so'))
cmd=''.join(f'native-step {n} {k}\n' for n,k in BOOT)+'quit\n'
with open(d/'session.log','wb') as log:
 subprocess.run([d/'mgba-rom-test','-l','0',d/'test.gba'],cwd=d,env=env,input=cmd.encode(),stdout=log,timeout=45,check=True)
assert (d/'test.gba').read_bytes()==rom and (d/'test.sav').read_bytes()==save and not (d/'export.sav').exists()
lines=(d/'session.log').read_text().splitlines()
print(lines[0]);print([l for l in lines if l.startswith('G ')][-1]);print(lines[-1])
g=[l for l in lines if l.startswith('G ')][-1]
assert g.startswith('G 1386 ') and 'in 0 transition 0 lock 0 fade 0 valid 1 map 24,53 xy 30,47' in g and 'counter 142 party 6' in g and 'task 0' in g
assert lines[0]=='Native temporary flash loaded and clone matched'
assert not any(l.startswith(('BEND ','X32 ')) for l in lines)
for name in ['battle_util.o','battle_controllers.o','lab/lab.gba']:
 assert (P/'build'/name).read_bytes()==(P.parent/'readback/candidate'/name).read_bytes()
print('PASS',sha(rom))
