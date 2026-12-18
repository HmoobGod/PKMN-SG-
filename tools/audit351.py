"""Recognize a noncontact drain when the other owned battler has fainted."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
a=s.index("  need(target in (1,3) and owned(before,b^2)")
z=s.index("   need(all(snapshot['positions']",a)
s=s[:a]+'''  ally=b^2
  lone=move in (71,72,202) and after['turn']>0 and mask_known and all(
      snapshot['absent']&(1<<ally) and u16(snapshot['mons'][ally],42)==0 for snapshot in (before,after))
  need(target in (1,3) and (lone or (owned(before,ally) and owned(after,ally)
       and identity(before,ally)==identity(after,ally))),'drain partner/foe target')
  for snapshot in (before,after):
   absent=snapshot['absent'] & ~(1<<ally) if lone else snapshot['absent']
   live_pair=(b,target) if lone else (b,ally,target)
   if absent:
    gone=target^2
    need((move in (409,141) or (move in (71,72,202) and after['turn']>0 and mask_known))
         and absent==1<<gone and u16(snapshot['mons'][gone],42)==0 and all(alive(snapshot,i) for i in live_pair),'drain resolved opposing KO')
    need(u16(snapshot['mons'][b],42)<u16(snapshot['mons'][b],46) and before['absent']==after['absent'],'injured cleanup actor and stable absence')
   else:
    need(all(alive(snapshot,i) for i in range(4) if not lone or i!=ally),'drain both foes alive')
'''+s[z:]
p.write_text(s)
