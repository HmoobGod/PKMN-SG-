"""Apply Patch117 on an exact restored Patch108 tree, including modes and timestamps."""
from pathlib import Path
import hashlib,json,shutil,os,stat,sys
root=Path(sys.argv[1]); own=Path(__file__).resolve().parent
sha=lambda f:hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
def manifest(name):return {n:h for h,n in (l.split('  ',1) for l in (own/name).read_text().splitlines())}
a=manifest('parent-tree117.sha256');b=manifest('new-tree117.sha256');assert set(a)==set(b)
assert all(sha(root/n)==h for n,h in a.items())
for n,v in json.loads((own/'metadata-delta117.json').read_text()).items():
 x=own/'delta117'/n;assert sha(x)==b[n];shutil.copy2(x,root/n);os.chmod(root/n,v['mode']);os.utime(root/n,ns=((root/n).stat().st_atime_ns,v['mtime_ns']))
assert all(sha(root/n)==h for n,h in b.items());print('Exact Patch117 restore PASS',len(b))
