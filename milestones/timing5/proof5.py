"""Check recovery and survival from observed HP changes before postbattle XP."""
import json,sys,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'final5/candidate/lab/host'))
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
 rec=sum(max(0,y[1][0]-x[1][0]) for x,y in zip(vals,vals[1:]))
 print(d.name,r['status'],hp,rec)
 return vals,r['moves'],rec
k='kiss-743-walrein-pair-199'
x,m,_=trace(P/'variation/after'/k)
y,n,_=trace(P/'probes5/after'/k)
assert m[:8]==n[:8] and m[8]==[4,0,584,1] and n[8]==[4,0,577,1]
assert [4,[100,2,229,204]] in x and [4,[123,0,229,204]] in y
assert y[-1][1][0] and y[-1][1][2] and not sum(y[-1][1][1::2])
k='dragon-walrein-sealeo-198'
x,m,u=trace(P/'final4'/k)
y,n,v=trace(P/'final5'/k)
assert v>u and y[-1][1][0]>x[-1][1][0] and not y[-1][1][2]
print('Recovery checks passed')
