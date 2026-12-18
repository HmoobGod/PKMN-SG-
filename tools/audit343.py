import sys
from pathlib import Path
p=Path(sys.argv[1]);s=p.read_text()
assert s.count('71,72,202,577)')==4
s=s.replace('71,72,202,577)','71,72,202,577,409,141)').replace("(3,1,1) and after['count']==4 and r[phase]==3,'special drain","(3,1,0 if move in (409,141) else 1) and after['count']==4 and r[phase]==3,'drain").replace('if move==577:need','if move in (577,409,141):need')
assert '0 if move in (409,141)' in s
p.write_text(s)
