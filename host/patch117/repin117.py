"""Rebind exact host ROM symbols after a single linked-object update; no guest modifications."""
import pathlib as P,sys,re,collections,json,hashlib
oldnm,newnm,host,oldrom,newrom,prior=sys.argv[1:]; host=P.Path(host); old=P.Path(oldrom).read_bytes();new=P.Path(newrom).read_bytes();B=0x8000000
def symbols(p):
 d=collections.defaultdict(list)
 for l in P.Path(p).read_text().splitlines():
  s=l.split()
  if len(s)==4 and all(re.fullmatch('[0-9a-fA-F]+',v) for v in s[:2]):d[s[3]].append((int(s[0],16),int(s[1],16),s[2]))
 return {n:sorted(v) for n,v in d.items()}
A,D=symbols(oldnm),symbols(newnm);M={};ram=0
for n,x in A.items():
 if n not in D or len(x)!=len(D[n]):continue
 for a,b in zip(x,D[n]):
  if 0x02000000<=a[0]<0x04000000:assert a==b,(n,a,b);ram+=1
  if B<=a[0]<0xa000000 and a[1:]==b[1:]:
   for off in (0,1):M[a[0]+off]=b[0]+off
# For prior interior script pins, use a same-size enclosing symbol and validate exact prefix bytes.
known={int(v,16) for v in json.loads(P.Path(prior).read_text()).values()}; proof={}
for v in sorted(known):
 x=v if v>=B else v+B; matches=[]
 for n,aa in A.items():
  if len(aa)!=len(D.get(n,[])):continue
  for a,b in zip(aa,D[n]):
   if a[0]<=x<a[0]+a[1] and a[1:]==b[1:]:matches.append((a[1],n,a,b))
 assert matches,(hex(v),'no same-size containing symbol');_,n,a,b=min(matches);off=x-a[0];dest=b[0]+off
 if off>1:
  # Prefix includes relocated pointer fields; compare pointer-aware normalized data.
  p=old[a[0]-B:x-B+2];q=new[b[0]-B:dest-B+2]
  j=0
  while j<len(p):
   if p[j]==q[j]:j+=1;continue
   ok=False
   for k in range(max(0,j-3),j+1):
    if k+4>len(p):continue
    u=int.from_bytes(p[k:k+4],'little');w=int.from_bytes(q[k:k+4],'little')
    if u in M and M[u]==w:j=k+4;ok=True;break
   assert ok,(n,hex(v),p.hex(),q.hex(),j)
 M[v]=dest if v>=B else dest-B;proof[hex(v)]={'new':hex(M[v]),'symbol':n,'offset':off}
x=A['gMovesInfo'][0];y=D['gMovesInfo'][0];assert x[1]==y[1]==936*72
assert all(old[x[0]-B+i*72+8:x[0]-B+i*72+14]==new[y[0]-B+i*72+8:y[0]-B+i*72+14] for i in range(936))
used={};unknown=collections.defaultdict(set)
for f in host.iterdir():
 if f.suffix not in ('.c','.h','.py','.sh'):continue
 t=f.read_text()
 def sub(m):
  a=int(m[2] or m[3],16)
  if a in M:used[a]=M[a];return (m[1] or '')+format(M[a],'0'+str(len(m[2] or m[3]))+'x')
  if m[1] and B<a<0xa000000 and not (f.name=="save_preflight.py" and a==0x08012025):unknown[f.name].add(hex(a))
  return m[0]
 t=re.sub(r'(?<![\w])(?:(0[xX])([0-9a-fA-F]+)|([0-9a-fA-F]{7,8}))(?![0-9a-fA-F])',sub,t).replace(hashlib.sha256(old).hexdigest(),hashlib.sha256(new).hexdigest());f.write_text(t)
assert known<=set(used),(known-set(used));assert not unknown,dict(unknown)
(host/'repin117.json').write_text(json.dumps({'ram_symbols_unchanged':ram,'move_metadata_rows':936,'known':proof,'used':{hex(k):hex(v) for k,v in used.items()}},indent=2));print('repin PASS',len(used),'RAM',ram,'metadata 936')
