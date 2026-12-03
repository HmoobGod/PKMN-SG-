from pathlib import Path
import os,subprocess,re,shlex
lab=Path(__file__).resolve().parent
root=Path('/tmp/p97/root/source')
parent=Path('/mnt/data/p124/p123/build123.sh').read_text().splitlines()
compile=next(x for x in parent if x.startswith('arm-none-eabi-cpp'))
link=next(x for x in parent if x.startswith('(cd build/emerald'))
for name in ['battle_main','field_control_avatar']:
    source=(root/'src'/f'{name}.c').read_text()
    if name=='battle_main':
        key='extern const struct BgTemplate gBattleBgTemplates[];'
        assert source.count(key)==1
        source=source.replace(key,(lab/'sg_lab.inc').read_text()+'\n'+key)
        key='            CreateNPCTrainerParty(&gEnemyParty[0], TRAINER_BATTLE_PARAM.opponentA, TRUE);'
        assert source.count(key)==1
        source=source.replace(key,'            if (!SGLabEnemy())\n            {\n'+key).replace('            SetWildMonHeldItem();\n            CalculateEnemyPartyCount();','            SetWildMonHeldItem();\n            }\n            CalculateEnemyPartyCount();',1)
    else:
        key='    if (CheckForTrainersWantingBattle() == TRUE)'
        assert source.count(key)==1
        source=source.replace(key,'    extern bool32 SGLabStart(void);\n    if (input->pressedAButton && SGLabStart()) return TRUE;\n\n'+key)
    tmp=root/'src'/f'sg_lab_{name}_tmp.c'
    assert not tmp.exists();tmp.write_text(source)
    try:
        cmd=compile.replace('src/battle_util.c',f'src/{tmp.name}').replace('build/emerald/src/battle_util.o',str(lab/f'{name}.o'))
        subprocess.run(['bash','-o','pipefail','-c',cmd],cwd=root,check=True,env={**os.environ,'PATH':'/tmp/p97/root/toolchain/bin:'+os.environ['PATH']})
    finally:tmp.unlink()
    link=link.replace(f'src/{name}.o',str(lab/f'{name}.o'))
link=link.replace('../../Soulgold.map',str(lab/'lab.map')).replace('../../Soulgold.elf',str(lab/'lab.elf'))
env={**os.environ,'PATH':'/tmp/p97/root/toolchain/bin:'+os.environ['PATH']}
subprocess.run(['bash','-o','pipefail','-c',link],cwd=root,check=True,env=env)
subprocess.run([str(root/'tools/gbafix/gbafix'),str(lab/'lab.elf'),'-tSG LAB ONLY','-cBPEE','-m01','-r0','--silent'],check=True,env=env)
subprocess.run(['arm-none-eabi-objcopy','-O','binary','--pad-to=0x0a000000','--gap-fill=0xff',str(lab/'lab.elf'),str(lab/'lab.gba')],check=True,env=env)
