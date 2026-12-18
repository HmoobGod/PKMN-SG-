from pathlib import Path
import hashlib, sys
f=Path(sys.argv[1])
s=f.read_text()
old="move in (409,141) and snapshot['absent']==1<<gone"
new="(move in (409,141) or (move in (71,72,202) and after['turn']>0 and mask_known)) and snapshot['absent']==1<<gone"
assert s.count(old)==1
f.write_text(s.replace(old,new))
