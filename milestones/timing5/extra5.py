"""Run 18 extra seed pairs against saved M5 controls. Supply a fresh sibling build directory."""
import concurrent.futures,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent
def read(f):return json.loads(f.read_text())
groups=['probes5','general5','dragons5']
controls={k:(g,v[1]) for g in groups for k,v in read(P/g/'comparison.json').items()}
assert __debug__ and len(controls)==18
def job(k):
 g,v=controls[k]
 prior=P/g/'after'/k
 name,seed=k.rsplit('-',1)
 if dry:
  assert read(prior/'scenario.json')==dict(read(P/'p353/cases'/(name+'.json')),seed=int(seed))
  assert read(prior/'report.json')['status']==v['status']
  return k,v
 key,result=runner.run((name,int(seed)))
 assert k==key
 return k,result
if __name__=='__main__':
 dry=sys.argv[1]=='--check'
 if not dry:
  build=Path(sys.argv[1]).resolve()
  assert build.parent==P and (build/'observer.ready').exists()
  sys.path.insert(0,str(build))
  import screen as runner
  runner.root=build
  runner.P=build/'extra'
  runner.P.mkdir()
  runner.contact=lambda k:False
 with concurrent.futures.ThreadPoolExecutor(2) as pool:
  results=dict(pool.map(job,sorted(controls)))
 if not dry:
  (runner.P/'results.json').write_text(json.dumps(results,indent=2))
  # Use the existing native event verifier for both arms.
  ctx={'__file__':str(build/'verify.py')}
  exec((P/'p353/verify353.py').read_text().split('summary={}')[0].replace('parent=Path(sys.argv[1]).resolve()', 'parent=P.parent/"final5"'),ctx)
  for k,(g,v) in controls.items():
   for folder,version,row in [(P/g/'after',P/'final5',v),(runner.P,build,results[k])]:
    a,r,_,_,_,hp,c,_=ctx['evidence'](folder/k,version/'candidate/lab')
    assert c==read(P/g/'after'/k/'scenario.json') and r['status']==row['status'] and hp==row['party']
    if r['status']=='VICTORY':assert all(hp) and any(' outcome 1 ' in l for l in r['outcome_receipts'])
 lost=[k for k,(_,v) in controls.items() if v['status']=='VICTORY' and results[k]['status']!='VICTORY']
 print('Extra controls',len(results),'wins',sum(v['status']=='VICTORY' for v in results.values()),'lost',lost)
 assert not lost
