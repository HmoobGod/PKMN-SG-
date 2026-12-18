from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
k="   need(u16(snapshot['mons'][b],42)<u16(snapshot['mons'][b],46),'drain injured actor')"
assert s.count(k)==1
p.write_text(s.replace(k,"""   if move in (141,409) and u16(snapshot['mons'][b],42)==u16(snapshot['mons'][b],46):
    need(u16(snapshot['mons'][b^2],42)<u16(snapshot['mons'][b^2],46) and after['turn']>0 and mask_known and r[phase]==3,'offensive drain with injured partner')
   else:
 """+k))
