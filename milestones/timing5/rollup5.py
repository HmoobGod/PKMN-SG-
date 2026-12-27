"""Compare identical seeded native fixtures with the accepted Milestone 4."""
from pathlib import Path
import json,hashlib,collections,subprocess
P=Path(__file__).resolve().parent
def read(p):return json.loads((P/p).read_text())
def sha(f):return hashlib.sha256((P/f).read_bytes()).hexdigest()
assert __debug__
assert sha('final5/candidate/lab/lab.gba')=='d540eada3f4fd2a59963b08aa01a93d21968dad594a5881a8658647f6f558f9e'
assert sha('final5/battle_util.c')=='872043f0031c60c287a521d6c0ec004a78ebd83363342d7cd07418ad9e48de59'
assert sha('m5production/production.gba')=='503f85f97bc0334d01f96484108f7086d60002e316278ee80755eb0b6cd17f3a'
assert sha('final5/override/test.sav')==sha('sg213/fixtures/disposable142.sav')=='e4d7fcbe02935f585e61024bd5f0735744bdc3b2d37a57b3195b976692e23220'
assert json.loads(subprocess.check_output(['python','-B',P/'final5/verify_manual341.py']))==read('final5/manual.json')
assert read('final5/manual.json')['status']=='PASS'
old=read('final4/verified.json')
new=read('final5/verified.json')
raw=read('final5/results.json')
assert old.keys()==new.keys()==raw.keys() and len(old)==99
frozen=[k for k in old if k.endswith('-198')]
assert len(frozen)==79
gains=[];changed={};regressions=[];samples=collections.Counter()
for k,v in new.items():
 prior=old[k]
 assert v['status']==raw[k]['status'] and v['party']==raw[k]['party']
 samples.update(v['counts'])
 if prior['status']=='VICTORY' and v['status']!='VICTORY':regressions.append(k)
 if v['unchanged']:
  assert prior['party']==v['party'] and prior['status']==v['status']
 else:
  assert v['prior_status']==prior['status'] and prior['party']==v['prior_party']
  if v['status']=='VICTORY':
   assert all(v['party'])
   if prior['status']!='VICTORY':gains.append(k)
  changed[k]=dict(hp=sum(v['party'])-sum(prior['party']),turns=v['turns'][1]-v['turns'][0],pp=v['pp'][1]-v['pp'][0],faints=prior['party'].count(0)-v['party'].count(0))
def totals(keys):
 ww=[k for k in keys if old[k]['status']==new[k]['status']=='VICTORY' and k in changed]
 return dict(count=len(keys),before=sum(old[k]['status']=='VICTORY' for k in keys),after=sum(new[k]['status']=='VICTORY' for k in keys),faints_prevented=sum(changed[k]['faints'] for k in keys if k in changed),changed_wins=len(ww),retained_win_changes={field:sum(changed[k][field] for k in ww) for field in ['hp','turns','pp']})
print(json.dumps(dict(frozen=totals(frozen),full=totals(old),reserve=totals([k for k in frozen if old[k]['status']=='HOLD' and len(old[k]['party'])==3]),no_reserve=totals([k for k in frozen if old[k]['status']=='HOLD' and len(old[k]['party'])==2]),counts=dict(samples),regressions=regressions,gains=sorted(gains),stops=[k for k in frozen if new[k]['status']!='VICTORY'],sampling=[k for k,v in new.items() if v.get('sampling')],changed=changed),indent=2))
assert not regressions
