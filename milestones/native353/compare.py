"""Re-audit native logs with the accepted lab verifier and match exact inputs."""
import sys,json,os
from pathlib import Path
P=Path(__file__).resolve().parent
base=P.parent/'p353'
root=Path(sys.argv[1]).resolve()
ref=Path(sys.argv[2]).resolve()
if not __debug__:raise RuntimeError('Assertions required')
src=(base/'verify353.py').read_text().split('def events(')[0]
ctx={'__file__':str(base/'verify353.py')}
exec(compile(src,'verify353.py','exec'),ctx)
ctx['prepaths'][root/'candidate/lab']=root/'preflight341.py'
def read(p):return json.loads(p.read_text())
def audit(path,lab):
    _,r,_,_,_,hp,cfg,_=ctx['evidence'](path,lab/'candidate/lab')
    assert (r['status']=='VICTORY')==any(' outcome 1 ' in l for l in r['outcome_receipts'])
    return cfg,dict(status=r['status'],hp=hp,pp=r['pp_debits'],moves=r['moves'],turns=max((m[0]+1 for m in r['moves']),default=0))
rows={}
for key in read(P/'results.json'):
    name,seed=key.rsplit('-',1)
    cfg,after=audit(P/key,root)
    orig=read(base/'cases'/(name+'.json'))
    assert cfg==dict(orig,seed=int(seed))
    beforepath=base/('candidate-'+name) if orig['seed']==int(seed) else ref/key
    old,before=audit(beforepath,base)
    assert old==cfg
    rows[key]=dict(before=before,after=after)
    if before!=after:print(key,before['status'],after['status'],before['hp'],after['hp'],after['moves'][:2])
(P/'comparison.json').write_text(json.dumps(rows,indent=2))
print(ctx['tot'])
