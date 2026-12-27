"""Mutate in-memory observed frames only. No emulator, no guest writes."""
import copy,sys,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
lab=P/'candidate/lab'
sys.path.insert(0,str(lab/'host'))
import tactical_audit32 as a
rom=(lab/'lab.gba').read_bytes()
lines=subprocess.check_output(['zstd','-dc',P/'kiss-743-walrein-pair-198/session.log.zst'],text=True).splitlines()
prev=None
for line in lines:
 if not line.startswith('X32 '):continue
 cur=a.decode(line)
 if prev is not None and cur['turn']==0 and a.response(prev,cur,0,rom):break
 prev=cur
else:raise AssertionError('missing early hit')
assert a.response(prev,cur,0,rom)['move']==577
def put(data,i,v):return data[:i]+bytes([v])+data[i+1:]
for k in ['absence','mask','phase','field','stage','alternative','notice','order','power','accuracy','PP']:
 b=copy.deepcopy(prev);c=copy.deepcopy(cur);r=rom
 if k=='absence':c['absent']=2
 if k=='mask':b['double']=put(b['double'],12,b['double'][12]|1)
 if k=='phase':b['double']=put(b['double'],11,2)
 if k=='field':b['field']=1
 if k=='stage':b['mons']=(put(b['mons'][0],24,7),*b['mons'][1:])
 if k=='alternative':b['mons']=(put(b['mons'][0],38,0),*b['mons'][1:])
 if k=='notice':c['notice']=bytes(20)
 if k=='order':r=put(r,a.MOVE_BASE+577*a.MOVE_SIZE+16,1)
 if k=='power':r=put(r,a.MOVE_BASE+577*a.MOVE_SIZE+11,10)
 if k=='accuracy':r=put(r,a.MOVE_BASE+577*a.MOVE_SIZE+12,218)
 if k=='PP':c['mons']=(put(c['mons'][0],37,0),*c['mons'][1:])
 try:ev=a.response(b,c,0,r)
 except ValueError as exc:print(k,'rejected',exc)
 else:raise AssertionError((k,ev))
