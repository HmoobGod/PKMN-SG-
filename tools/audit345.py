from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
k="   need(snapshot['absent']==0 and all(alive(snapshot,i) for i in range(4)),'drain both foes alive')"
assert s.count(k)==1
p.write_text(s.replace(k,"""   if snapshot['absent']:
    gone=target^2
    need(move in (409,141) and snapshot['absent']==1<<gone and u16(snapshot['mons'][gone],42)==0 and all(alive(snapshot,i) for i in (b,b^2,target)),'drain resolved opposing KO')
    need(u16(snapshot['mons'][b],42)<u16(snapshot['mons'][b],46) and before['absent']==after['absent'],'injured cleanup actor and stable absence')
   else:
    need(all(alive(snapshot,i) for i in range(4)),'drain both foes alive')"""))
