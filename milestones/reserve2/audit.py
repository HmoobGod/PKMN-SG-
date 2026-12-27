"""Apply Patch353 native combat and sampling checks to every matched pair."""
from pathlib import Path
import json,sys,time,hashlib
import rescue
P=Path(__file__).resolve().parent
old=P.parent/'p353'
assert __debug__
raw=(old/'verify353.py').read_text()
head=raw[:raw.index('summary={}')].replace('parent=Path(sys.argv[1]).resolve()', 'parent=P.parent/"p353"')
body=raw[raw.index(' a,r,u,z,_,hp,c,_=evidence'):raw.index(" assert n=='ice-mixed-725'")]
body=body.replace('assert c==d==json.load(open(f))','assert c==d==dict(json.load(open(f)),seed=seed)').replace("n!='ice-mixed-725' and ","")
script=head+'''summary={}
for key in jobs:
 n=key
 case,suffix=key.rsplit('-',1)
 seed=int(suffix)
 f=parent/'cases'/(case+'.json')
 p=parent/('candidate-'+case) if seed==198 else parent.parent/'batch'/key
 q=P/key
'''+body+'''
 assert t['status']=='VICTORY' and all(hq),n
 if r['status']=='VICTORY':
  assert all(hp) and sum(hq)>sum(hp) and t['pp_debits']<=r['pp_debits'],n
  assert max(m[0] for m in t['moves'])<=max(m[0] for m in r['moves']),n
 else:
  assert r['status']=='HOLD' and 0 in hp,n
 result=rescue.analyze(q)
 assert result and all(result['combat_hp'])
 summary[n]=dict(status=t['status'],unchanged=False,party=hq,rescue=result,prior_status=r["status"],prior_party=hp)
'''
code=compile(script,'native_replay','exec')
def stamp(key):
 case,seed=key.rsplit('-',1)
 ref=old/('candidate-'+case) if seed=='198' else old.parent/'batch'/key
 h=hashlib.sha256()
 for d in [ref,P/key]:
  for name in ['scenario.json','report.json','audit.json','session.log.zst','error.log','pins.txt','tactical_audit32.py']:
   h.update((d/name).read_bytes())
 return h.hexdigest()
summary={}
expected={k+'-198' for k in json.loads((old/'summary353.json').read_text())}
focus={r['case'] for r in json.loads((P.parent/'batch/groups.json').read_text())['reserve available / same faint pattern']}
expected.update(k+'-'+str(s) for k in focus|{'ice-cover-140'} for s in [199,200])
assert len(expected)==99
if '--resume' in sys.argv:
 for k,item in map(json.loads,(P/'audit.jsonl').read_text().splitlines()):
  if item['unchanged'] and k in expected and stamp(k)==item['pair_sha256']:summary[k]=item
for i in range(1200):
 for key in sorted(expected-summary.keys()):
  d=P/key
  if not (d/'session.log.zst').exists() or (d/'test.gba').exists():continue
  ctx={'__file__':str(P/'audit.py'),'jobs':[key],'rescue':rescue}
  exec(code,ctx)
  item=ctx['summary'][key]
  item.update(pair_sha256=stamp(key),counts=dict(ctx['tot']))
  summary[key]=item
  with (P/'audit.jsonl').open('a') as f:f.write(json.dumps([key,item])+'\n')
 if set(summary)==expected:break
 time.sleep(2)
assert set(summary)==expected
assert json.load(open(P/'manual.json'))['status']=='PASS'
(P/'verified.json').write_text(json.dumps(summary,indent=2))
