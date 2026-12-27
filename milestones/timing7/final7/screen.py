"""Run independent seed variants of previously held native battles."""
from pathlib import Path
import concurrent.futures as futures, json, sys, subprocess, hashlib, os
P=Path(__file__).resolve().parent
base=P.parent/'p353'
save=P.parent/'sg213/fixtures/disposable142.sav'
def read(p):return json.loads(p.read_text())
def run(job):
    name,seed=job
    if contact(f'{name}-{seed}'):
        import time
        for i in range(600):
            if (P/'observer.ready').exists():break
            time.sleep(2)
        else:raise RuntimeError('missing contact audit')
    cfg=read(base/'cases'/(name+'.json'))
    cfg['seed']=seed
    key=f'{name}-{seed}'
    config=P/(key+'.json')
    config.write_text(json.dumps(cfg,indent=2))
    lab=root/'candidate/lab'
    out=P/key
    with (P/(key+'.log')).open('wb') as log:
        for args in [[root/'preflight341.py',lab/'lab.gba',config],[lab/'scenario.py',config,out,'--save',save,'--frames','6000']]:
            subprocess.run([sys.executable,'-B',*args],stdout=log,stderr=subprocess.STDOUT,check=True,timeout=420)
    r=read(out/'report.json')
    if r['gaps'] or r['nonneutral_samples'] or (out/'error.log').stat().st_size:raise ValueError(key)
    pins={n:h for h,n in (l.split() for l in (out/'pins.txt').read_text().splitlines())}
    for n,h in pins.items():
        if hashlib.sha256((out/n).read_bytes()).hexdigest()!=h:raise ValueError(n)
    if (out/'test.sav').read_bytes()!=save.read_bytes():raise ValueError('save')
    party=bytes.fromhex([l.split()[2] for l in (out/'session.log').read_text().splitlines() if l.startswith('P84 ')][-1])
    hp=[int.from_bytes(party[96*i+82:96*i+84],'little') for i in range(len(cfg['player']))]
    subprocess.run(['zstd','-q','--rm',out/'session.log'],check=True)
    for n in pins:(out/n).unlink()
    for n in ['cmd']:
        (out/n).unlink(missing_ok=True)
    print(key,r['status'],hp,flush=True)
    return key,dict(status=r['status'],party=hp,pp=r['pp_debits'],moves=r['moves'],receipts=r['outcome_receipts'])
if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    all_keys=read(P.parent/'final6b/verified.json')
    def contact(k):
        party=read(P.parent/'final6b'/k/'scenario.json')['player']
        return len(party)==2 and any(set(m['moves'])&{141,409} for m in party)
    jobs=[(k[:-4],int(k[-3:])) for k in sorted(all_keys,key=lambda k:(k not in read(P.parent/'metrics6.json')['stops'],contact(k),not k.startswith(('cover-','ice-','leaf-','spread-')),k)) if not (P/k).exists()]
    with futures.ThreadPoolExecutor(5) as pool:
        (P/'results.json').write_text(json.dumps(dict(pool.map(run,jobs)),indent=2))
