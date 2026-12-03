"""Patch124 disposable native scenario runner. No save exports or combat keys."""
import argparse, contextlib, hashlib, importlib.util, io, json, os, pathlib, re, shutil, struct, subprocess, time
P=pathlib.Path(__file__).resolve().parent
BASE_SHA='ed658df6515776ce3a102b638c507372007ba7589e92236d83a698582076c270'
SAVE_SHA='e4d7fcbe02935f585e61024bd5f0735744bdc3b2d37a57b3195b976692e23220'
CORE_SHA='4304688a0b44007cca23c9e887af17c44530fd602ee3d1e57a232da397bec769'
BRIDGE_SHA='ea027efc759251cc1a879543d5216ebe1b8a2078c01285de55cdcad84ab3eb65'
OFFSET=0x466abc
SIZE=504
MAGIC=0x53474c42
FIELDS=('species','level','ability_slot','item','hp_percent','status')
BOOT=[(300,0),(1,8),(60,0),(1,8),(60,0),(1,1),(60,0),(1,1),(600,0),(1,1),(300,0)]
sha=lambda b:hashlib.sha256(b).hexdigest()
def require(condition,message):
    if not condition:raise ValueError(message)
def encode(config):
    require(type(config['seed']) is int and 0<=config['seed']<=0xffffffff,'seed')
    # This first revision is validated only for the normal Jake doubles context.
    require(config['trainer']==430 and config['doubles']==1,'only verified doubles context')
    words=[MAGIC,config['seed'],config['trainer'],config['doubles'],len(config['player']),len(config['enemy'])]
    for side in ('player','enemy'):
        team=config[side];require(2<=len(team)<=6,'2-6 battlers per side')
        for m in team:
            vals=[m[k] for k in FIELDS];moves=m['moves']
            require(all(type(v) is int for v in vals+moves),'integer configuration fields')
            species,level,ability,item,hp,status=vals
            require(1<=species<=65535 and 1<=level<=100 and 0<=ability<3 and 0<=item<=65535 and 1<=hp<=100,'mon configuration')
            require(status in (0,1,2,3,4,5,6,7,8,16,32,64,128,4096),'single valid status')
            require(1<=len(moves)<=4 and all(0<v<936 for v in moves),'move IDs')
            words+=vals+moves+[0]*(4-len(moves))
        words += [0]*(10*(6-len(team)))
    data=struct.pack('<126I',*words);require(len(data)==SIZE,'configuration size');return data
def make_rom(base,config):
    require(sha(base)==BASE_SHA and base[0xa0:0xac]==b'SG LAB ONLY\0','exact disposable lab ROM only')
    require(struct.unpack_from('<I',base,OFFSET)[0]==MAGIC,'scenario magic')
    data=encode(config);rom=base[:OFFSET]+data+base[OFFSET+SIZE:]
    require(len(rom)==len(base),'ROM size');return rom
def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def run(config,base,save,out,max_frames=7200):
    require(sha(save)==SAVE_SHA,'only certified142 base copy')
    out.mkdir(parents=True,exist_ok=False)
    rom=make_rom(base,config);(out/'test.gba').write_bytes(rom);(out/'test.sav').write_bytes(save)
    for name,digest in [('mgba-rom-test',CORE_SHA),('bridge32.so',BRIDGE_SHA)]:
        src=P/'host'/name;require(sha(src.read_bytes())==digest,'host pin '+name);shutil.copy2(src,out/name)
    for name in ('step.py','tactical_audit32.py'):shutil.copy2(P/'host'/name,out/name)
    # Rebind the audit hash only. The sole ROM data change is the configuration block.
    auditpath=out/'tactical_audit32.py';s=auditpath.read_text();require(BASE_SHA in s,'audit base pin');auditpath.write_text(s.replace(BASE_SHA,sha(rom)))
    (out/'pins.txt').write_text(''.join(f'{sha((out/n).read_bytes())}  {n}\n' for n in ('test.gba','test.sav','mgba-rom-test','bridge32.so')))
    (out/'scenario.json').write_text(json.dumps(config,indent=2)+'\n');os.mkfifo(out/'cmd')
    fifo=os.open(out/'cmd',os.O_RDWR);env={**os.environ,'SG_PATCH105_NATIVE_TEST':'yes','SG_PATCH97_DISPOSABLE_NATIVE_AUTHORIZED':'yes','TEST_ROM':str(out/'test.gba'),'TEST_SAVE':str(out/'test.sav'),'LD_PRELOAD':str(out/'bridge32.so')}
    # No save or owner-selection authorization is needed for this neutral bench.
    log=open(out/'session.log','w');err=open(out/'error.log','w');proc=subprocess.Popen([str(out/'mgba-rom-test'),'-l','0',str(out/'test.gba')],cwd=out,env=env,stdin=fifo,stdout=log,stderr=err)
    st=load_module('step_'+out.name,out/'step.py');commands=[];started=False;status='HOLD';state=None
    def send(n,k):
        with contextlib.redirect_stdout(io.StringIO()):s,h,r=st.send(f'native-step {n} {k}')
        commands.append({'n':n,'key':k,'state':s,'holds':h});return s
    try:
        for _ in range(200):
            if proc.poll() is not None:raise RuntimeError('emulator exited during boot')
            if 'F 1 map' in (out/'session.log').read_text():break
            time.sleep(.05)
        else:raise RuntimeError('boot receipt missing')
        for n,k in BOOT:state=send(n,k)
        require(state['frame']==1386 and state['valid'] and (state['mapg'],state['mapn'],state['x'],state['y'],state['counter'],state['party'])==(24,53,30,47,142,6),'cold boot checkpoint mismatch')
        require(not any(state[k] for k in ('in','transition','fade','lock','task')),'field not settled')
        state=send(1,1);require(state['trainer']==430 and state['party']==len(config['player']),'fixture entry receipt')
        start=state['frame']
        while state['frame']-start<max_frames:
            state=send(min(600,max_frames-(state['frame']-start)),0)
            started|=bool(state['in'])
            if started and not state['in'] and state['outcome']:
                status='VICTORY' if state['outcome']==1 else 'TERMINAL_OTHER';break
        st.screen()
    finally:
        try:st.send('quit')
        except Exception:pass
        try:proc.wait(timeout=5)
        except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=5)
        os.close(fifo);log.close();err.close();(out/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
    require((out/'test.sav').read_bytes()==save,'input save mutated')
    require((out/'test.gba').read_bytes()==rom,'scenario ROM mutated')
    require(not (out/'error.log').read_bytes(),'native stderr not empty')
    auditor=load_module('audit_'+out.name,auditpath);lines=(out/'session.log').read_text().splitlines();audit=auditor.audit(lines,rom)
    (out/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    # Assert the initialized native battlers match requested species/moves and status.
    first=None
    for line in lines:
        if not line.startswith('X32 '):continue
        row=auditor.decode(line)
        if all(auditor.u16(row['mons'][i],0) for i in range(4)) and all(auditor.u16(row['mons'][i],46) for i in range(4)):
            first=row;break
    require(first is not None,'native battle party unavailable')
    initial=[]
    for b in range(4):
        m=first['mons'][b];expected=config['player' if b%2==0 else 'enemy'][b//2]
        hp=auditor.u16(m,42);maxhp=auditor.u16(m,46);moves=[auditor.u16(m,12+2*i) for i in range(4)]
        require(auditor.u16(m,0)==expected['species'] and moves==expected['moves']+[0]*(4-len(expected['moves'])),'native species/moves mismatch')
        require(hp==max(1,maxhp*expected['hp_percent']//100) and auditor.u32(m,84)==expected['status'],'native HP/status mismatch')
        require(m[44]==expected['level'] and m[23]>>6==expected['ability_slot'] and auditor.u16(m,48)==expected['item'],'native level/ability slot/item mismatch')
        initial.append({'battler':b,'species':expected['species'],'level':m[44],'ability_slot':m[23]>>6,'ability':auditor.u16(m,32),'item':auditor.u16(m,48),'hp':hp,'max_hp':maxhp,'moves':moves,'status':auditor.u32(m,84)})
    report={'status':status,'initial':initial,'samples':audit['samples'],'gaps':audit['gaps'],'nonneutral_samples':audit['nonneutral_samples'],'responses':len(audit['responses']),'pp_debits':len(audit['pp_debits']),'effects':len(audit['effect_candidates']),'moves':[[e[k] for k in ('turn','actor','move','target')] for e in audit['responses']],'outcome_receipts':[l for l in lines if l.startswith('BEND ')],'rom_sha256':sha(rom),'input_save_sha256':sha(save),'final_frame':state['frame']}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('scenario',type=pathlib.Path);a.add_argument('output',type=pathlib.Path);a.add_argument('--base',type=pathlib.Path,default=P/'lab.gba');a.add_argument('--save',type=pathlib.Path,required=True);a.add_argument('--frames',type=int,default=7200);args=a.parse_args()
    print(json.dumps(run(json.loads(args.scenario.read_text()),args.base.read_bytes(),args.save.read_bytes(),args.output.resolve(),args.frames),indent=2))
