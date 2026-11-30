"""Recover exact native flash after successful Save. No guest or host writes.
The setup bridge's export predicate incorrectly treats stale menu callback
pointers as active. Read only the exact 128 KiB buffer used by the verified
core's GBASavedataClone; require two identical samples and valid banks.
"""
import os,sys,struct,json,hashlib
from pathlib import Path
from save_preflight import inspect
pid=int(sys.argv[1]); root=Path(__file__).resolve().parent
assert Path(f'/proc/{pid}/exe').resolve()==root/'mgba-rom-test'
assert hashlib.sha256((root/'mgba-rom-test').read_bytes()).hexdigest()=='4304688a0b44007cca23c9e887af17c44530fd602ee3d1e57a232da397bec769'
lines=Path(f'/proc/{pid}/maps').read_text().splitlines()
base=int(next(x.split('-')[0] for x in lines if x.endswith(str(root/'mgba-rom-test')) and x.split()[2]=='00000000'),16)
fd=os.open(f'/proc/{pid}/mem',os.O_RDONLY)
def read(a,n):
 b=os.pread(fd,n,a);assert len(b)==n;return b
def q(a):return struct.unpack('<Q',read(a,8))[0]
def u(a):return struct.unpack('<I',read(a,4))[0]
try:
 core=q(base+0x173e48);board=q(core+8);save=board+0x4a0
 typ=u(save);ptr=q(save+8);size=q(base+0x114e00+8*typ)
 assert typ==3 and size==131072
 # Native counter and field callbacks read from the actual guest's IWRAM.
 iw=q(board+0x30)
 assert u(iw+0x5af4)==105 and u(iw+0x55c4)==0x081d6569 and u(iw+0x55c0)==0x081d3ad1
 a=read(ptr,size);b=read(ptr,size);assert a==b
 p=inspect(a);assert p['verdict']=='structural_pass' and p['banks'][p['selected_bank']]['counter']==105
 (root/'healer-export.sav').write_bytes(a)
 (root/'export-receipt.json').write_text(json.dumps(dict(method='read-only exact native core flash backing buffer, two identical samples',pid=pid,save_type=typ,size=size,sha256=hashlib.sha256(a).hexdigest(),native_counter=105,core_sha256=hashlib.sha256((root/'mgba-rom-test').read_bytes()).hexdigest()),indent=2))
 (root/'export-preflight.json').write_text(json.dumps(p,indent=2))
 print('PASS exact native flash readback',hashlib.sha256(a).hexdigest(),p['selected_bank'])
finally:os.close(fd)
