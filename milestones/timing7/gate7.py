"""Enforce all 117 matched pairs and summarize changed results."""
from pathlib import Path
import json
P=Path(__file__).resolve().parent
def read(f):return json.loads((P/f).read_text())
assert __debug__
prior=read('final6b/verified.json')
current=read('final7/verified.json')
extra=read('final7/extra/results.json')
assert len(prior)==len(current)==99 and prior.keys()==current.keys()
controls=read('final6b/extra/results.json')
assert len(controls)==18 and controls.keys()==extra.keys() and not prior.keys()&controls.keys()
assert 'lost []' in (P/'final7/extra.log').read_text() and not (P/'final7/extra.err').stat().st_size
def win(row):
 assert row['status'] in ('VICTORY','HOLD')
 if row['status']=='VICTORY':
  assert all(row['party'])
  return True
 return False
before=prior|controls
after=current|extra
assert sum(map(win,before.values()))==104
lost=[k for k in before if win(before[k]) and not win(after[k])]
assert not lost,lost
print('Wins',sum(map(win,after.values())),'of',len(after))
for k,x in sorted(before.items()):
 y=after[k]
 if x['party']!=y['party'] or win(x)!=win(y):
  print(k,x['status'],x['party'],y['status'],y['party'])
