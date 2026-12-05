#!/usr/bin/env python3
"""Link Patch145's exact tactical objects into the original gameplay engine.
Recover the verified parent123 tree first with restore_parent123_144.sh.
No lab scenario, fixture, battle-main replacement or field entry point.
"""
import hashlib, os, pathlib, shlex, subprocess, sys
P = pathlib.Path(sys.argv[1]).resolve()  # recovered Patch145 root
O = pathlib.Path(sys.argv[2]).resolve()  # new, empty output directory
R = pathlib.Path('/tmp/p97/root/source')
T = R.parent / 'toolchain/bin'
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()
expected = {
    P/'candidate/battle_util.o': 'e1e023ad5aa47f1b6d0ca3b7f508c582134a66e51e0f3dae28c4c480065bf2a6',
    P/'candidate/battle_controller_player.o': '5c8fd250c6a3c966c66f84f311e03e3faabe1bdde54d11334090edc1f65ff87f',
    P/'candidate/battle_util129.c': '89cf8855351fefad94718d0fd04dab0fb36bcf852f0c58d5454c7b238e61e379',
    R/'build/emerald/src/battle_main.o': '14d4f4037a7b256446598745527d33cc2077261754c1e5e02698ff7750c3903e',
    R/'build/emerald/src/field_control_avatar.o': '2b671303323a4b427e509167ffbc86a7fde85e5144e7ad18c26e8376c4502761',
}
for path, digest in expected.items():
    if sha(path) != digest: raise ValueError(f'input hash mismatch: {path}')
# The compiler/linker objects and native engine must all be verified, not rebuilt.
subprocess.run(['sha256sum','-c',str(P/'parent123/new-tree123.sha256'),'--quiet'],cwd=R.parent,check=True)
O.mkdir(parents=True,exist_ok=False)
link = next(x for x in (P/'parent123/build123.sh').read_text().splitlines() if x.startswith('(cd build/emerald'))
for n in ('battle_util','battle_controller_player'):
    link = link.replace(f'src/{n}.o',shlex.quote(str(P/'candidate'/f'{n}.o')))
link = link.replace('../../Soulgold.map',shlex.quote(str(O/'production.map'))).replace('../../Soulgold.elf',shlex.quote(str(O/'production.elf')))
env = dict(os.environ, PATH=str(T)+':'+os.environ['PATH'])
subprocess.run(['bash','-o','pipefail','-c',link],cwd=R,env=env,check=True)
subprocess.run(['tools/gbafix/gbafix',str(O/'production.elf'),'-tPOKEMON SG','-cBPEE','-m01','-r0','--silent'],cwd=R,env=env,check=True)
subprocess.run(['arm-none-eabi-objcopy','-O','binary','--pad-to=0x0a000000','--gap-fill=0xff',str(O/'production.elf'),str(O/'production.gba')],cwd=R,env=env,check=True)
with (O/'production.nm').open('w') as f: subprocess.run(['arm-none-eabi-nm','-S','-n',str(O/'production.elf')],stdout=f,env=env,check=True)
nm = (O/'production.nm').read_text()
if any(x in nm for x in ('SGLabStart','gSGLabScenario','gSG135Fixture')): raise ValueError('lab entry or data leaked')
for name in ('SG129TrySwitchAction','SG129ChooseReserve'):
    if name not in nm: raise ValueError('missing player switch hook '+name)
if sha(O/'production.gba') != '268940037114fbbbfae0b966efa4ccdc19c0cff84350440d7cb1fd869b1970e3': raise ValueError('ROM output mismatch')
print('Patch146 exact production candidate PASS',sha(O/'production.gba'))
