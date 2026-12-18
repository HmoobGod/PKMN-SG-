from pathlib import Path
import sys
for f in map(Path,sys.argv[1:]):
 s=f.read_text()
 assert s.count('71,72,202)')==4
 s=s.replace('71,72,202)','71,72,202,577)').replace('noncontact Grass drain','special drain').replace("  need(target in (1,3) and owned(before,b^2) and owned(after,b^2) and identity(before,b^2)==identity(after,b^2),'drain partner/foe target')","  if move==577:need(after['turn']>0 and mask_known,'midbattle contact drain')\n  need(target in (1,3) and owned(before,b^2) and owned(after,b^2) and identity(before,b^2)==identity(after,b^2),'drain partner/foe target')")
 f.write_text(s)
