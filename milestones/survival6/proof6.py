"""Compare actual HP and chosen attacks before level changes."""
import json,sys,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'final6b/candidate/lab/host'))
import tactical_audit32 as a
def trace(d):
 r=json.loads((d/'report.json').read_text())
 vals=[]
 for line in subprocess.check_output(['zstd','-dc',d/'session.log.zst'],text=True).splitlines():
  if not line.startswith('X32 '):continue
  row=a.decode(line)
  if not all(a.u16(m,46) for m in row['mons']):continue
  hp=[a.u16(m,42) for m in row['mons']]
  if not vals or hp!=vals[-1][1]:vals.append([row['turn'],hp])
  if not (hp[1] or hp[3]):break
 print(d.name,r['status'],hp,r['moves'][:4])
 return vals,r['moves']
k='mixed-725-364-198'
x,m=trace(P/'final5'/k)
y,n=trace(P/'final6b'/k)
assert n[0]==[0,0,10,3] and n[2]==[1,0,141,3] and n[1][2]==n[3][2]==129
assert any(t==1 and hp[3]==0 and hp[0] and hp[2] for t,hp in y)
assert y[-1][1][0] and y[-1][1][2] and not sum(y[-1][1][1::2])
for seed in [198,199,200]:
 k='dragon-walrein-pair-'+str(seed)
 x,m=trace(P/('final5' if seed==198 else 'dragons5/after')/k)
 y,n=trace(P/('final6b' if seed==198 else 'final6b/extra')/k)
 assert m[0][2]==345 and n[0][2]==202 and y[-1][1][0]>x[-1][1][0]
