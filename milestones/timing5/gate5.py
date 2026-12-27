"""Require every previously won case, including supplementary matched pairs."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
def load(path):return json.loads((P/path).read_text())
def won(row):
 if row['status']=='VICTORY':
  assert all(row['party'])
  return True
 assert row['status']=='HOLD'
 return False
old=load('final4/verified.json')
new=load('final5/verified.json')
assert __debug__ and new.keys()==old.keys() and len(new)==99
pairs={k:[old[k],new[k]] for k in new}
for group,n in [('probes5',8),('general5',6),('dragons5',4)]:
 v=load(group+'/comparison.json')
 assert len(v)==n and not pairs.keys()&v.keys()
 pairs.update(v)
 if group=='probes5':
  for k,rows in v.items():assert rows[0]==load('variation/comparison.json')[k][1]
 print(group,[sum(won(p[i]) for p in v.values()) for i in (0,1)])
assert len(pairs)==117
lost=[k for k,(x,y) in pairs.items() if won(x) and not won(y)]
print('Lost',lost)
assert not lost
assert won(pairs['kiss-743-walrein-pair-199'][1])
print('New wins',[k for k,(x,y) in pairs.items() if not won(x) and won(y)])
print('Total',[sum(won(p[i]) for p in pairs.values()) for i in (0,1)])
