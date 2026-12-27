from pathlib import Path
import json,sys
P=Path(__file__).resolve().parent
lab=P.parent
ctx={'__file__':str(lab/'final5/verify.py')}
exec((lab/'p353/verify353.py').read_text().split('summary={}')[0].replace('parent=Path(sys.argv[1]).resolve()', 'parent=P.parent/"final4"'),ctx)
read=lambda p:json.loads(p.read_text())
pairs={}
for f in sorted((lab/'variation/after').glob('*.result')):
 key=f.stem
 name,seed=key.rsplit('-',1)
 cfg=dict(read(lab/'p353/cases'/(name+'.json')),seed=int(seed))
 records=[]
 for tag,version in [('before','final4'),('after','final5')]:
  a,r,audit,rows,_,hp,c,_=ctx['evidence']((lab/'variation/after' if tag=='before' else P/tag)/key,lab/version/'candidate/lab')
  assert c==cfg
  assert (r['status']=='VICTORY')==any(' outcome 1 ' in l for l in r['outcome_receipts'])
  states=[]
  for z in rows:
   if not all(a.u16(m,46) for m in z['mons']):continue
   v=[a.u16(m,42) for m in z['mons']]
   if not states or states[-1]!=v:states.append(v)
   if not(v[1] or v[3]):break
  records.append(dict(status=r['status'],party=hp,pp=r['pp_debits'],turns=max(m[0] for m in r['moves'])+1,enemy_left=sum(states[-1][1::2]),first=r['moves'][:2]))
 pairs[key]=records
 print(key,*[(v['status'],v['party'],v['enemy_left']) for v in records])
assert len(pairs)==8
(P/'comparison.json').write_text(json.dumps(pairs,indent=2))
print(ctx['tot'])
