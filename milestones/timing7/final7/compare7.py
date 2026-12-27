"""Recheck scenario bytes and native event histories against the M6 lab."""
from pathlib import Path
import json,hashlib,sys,time
import rescue
P=Path(__file__).resolve().parent
old=P.parent/'final6b'
raw=(P.parent/'p353/verify353.py').read_text()
assert __debug__
head=raw[:raw.index('summary={}')].replace('parent=Path(sys.argv[1]).resolve()', 'parent=P.parent/"final6b"')
body=raw[raw.index(' a,r,u,z,_,hp,c,_=evidence'):raw.index(" assert n=='ice-mixed-725'")]
body=body.replace('assert c==d==json.load(open(f))','assert c==d==dict(json.load(open(f)),seed=seed)').replace("n!='ice-mixed-725' and ","")
# Identical sampled actions can produce different HP rolls. Retain the
# complete comparison as changed when the combat histories diverge.
body=body.replace("if r['moves']==t['moves']:", "if r['moves']==t['moves'] and hp==hq and events(a,z)==events(b,w):")
code=compile(head+'''summary={}
for n in jobs:
 case,suffix=n.rsplit('-',1)
 seed=int(suffix)
 f=parent.parent/'p353/cases'/(case+'.json')
 p=parent/n
 q=P/n
'''+body+'''
 assert c==d and r['initial']==t['initial']
 report=dict(same_recorded_moves=r['moves']==t['moves'],status=t['status'],party=hq,prior_party=hp,prior_status=r['status'],unchanged=False,
  turns=[max((m[0] for m in x['moves']),default=-1)+1 for x in (r,t)],pp=[r['pp_debits'],t['pp_debits']])
 if t['status']=='VICTORY':
  assert all(hq) and any(' outcome 1 ' in line for line in t['outcome_receipts'])
  if len(hq)==3 and any(2 in (row['party'][0],row['party'][2]) for row in w if all(b.u16(m,46)>0 for m in row['mons'])):
   report['rescue']=rescue.analyze(q)
  else:
   end=next(row for row in w if row['outcome']==1 and all(b.u16(m,46)>0 for m in row['mons']))
   assert all(b.u16(end['mons'][i],42)>0 for i in (0,2)) and all(b.u16(end['mons'][i],42)==0 for i in (1,3))
   report['finish_frame']=end['frame']
 summary[n]=report
''','native_m3','exec')
def stamp(name):
 h=hashlib.sha256()
 for root in [old,P]:
  for f in ['report.json','scenario.json','pins.txt','error.log','tactical_audit32.py','session.log.zst','audit.json']:
   h.update((root/name/f).read_bytes())
 return h.hexdigest()
summary={}
expected=set(json.loads((old/'verified.json').read_text()))
assert len(expected)==99
if '--resume' in sys.argv:
 for name,item in map(json.loads,(P/'audit.jsonl').read_text().splitlines()):
  if name in expected and item['stamp']==stamp(name):summary[name]=item
for i in range(1200):
 for key in sorted(expected-summary.keys()):
  d=P/key
  if not (d/'session.log.zst').exists() or (d/'test.gba').exists():continue
  ctx={'__file__':str(P/'compare7.py'),'jobs':[key],'rescue':rescue}
  exec(code,ctx)
  item=ctx['summary'][key]
  item.update(stamp=stamp(key),counts=dict(ctx['tot']))
  summary[key]=item
  with (P/'audit.jsonl').open('a') as f:f.write(json.dumps([key,item])+'\n')
 if set(summary)==expected:break
 time.sleep(2)
assert set(summary)==expected
assert json.load(open(P/'manual.json'))['status']=='PASS'
(P/'verified.json').write_text(json.dumps(summary,indent=2))
