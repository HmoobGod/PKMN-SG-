from pathlib import Path
import sys,struct
p=Path(sys.argv[1]);host=p/'host/tactical_audit32.py';s=host.read_text()
# Only the exact native Dazzling Gleam entry is newly certified by this
# witness. Preserve live native anchor, receipt, mask, PP and identity checks.
rom=(p/'lab.gba').read_bytes();import re
base=int(re.search(r'MOVE_BASE=0x([0-9a-f]+)',s).group(1),16);r=rom[base+72*605:base+72*606]
assert (struct.unpack_from('<H',r,8)[0],struct.unpack_from('<H',r,12)[0]>>7,(r[10]>>5)&3)==(1,6,1)
a="  need(kind==1 or spread43 or spread289 or (after['count']==2 and kind==6 and cat!=2 and move in SPREAD),'opponent target metadata')";assert s.count(a)==1
b="""  spread331=after['count']==4 and move==605 and (effect,kind,cat)==(1,6,1)
  if spread331:
   for snapshot in (before,after):
    need(alive(snapshot,target) and ((snapshot['absent']==(1<<(target^2)) and not alive(snapshot,target^2)) or (snapshot['absent']==0 and alive(snapshot,target^2))),'Dazzling Gleam live opponent-side scope')
    anchor=snapshot['positions'].index(1)
    if not alive(snapshot,anchor):anchor ^= 2
    need(target==anchor and alive(snapshot,anchor),'Dazzling Gleam native anchor')
  need(kind==1 or spread43 or spread289 or spread331 or (after['count']==2 and kind==6 and cat!=2 and move in SPREAD),'opponent target metadata')"""
host.write_text(s.replace(a,b))
