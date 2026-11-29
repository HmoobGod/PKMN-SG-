from pathlib import Path
import collections,json,re,ast,hashlib,sys
w=Path(__file__).resolve().parent
oldroot=Path(sys.argv[1]); newroot=Path(sys.argv[2]); newrom=Path(sys.argv[3]); out=Path(sys.argv[4]);out.mkdir(exist_ok=True)
A,D=[collections.defaultdict(list) for _ in range(2)]
for d,f in [(A,oldroot/'result/logs/symbols.txt'),(D,newroot/'linked-logs/symbols.txt')]:
 for l in f.read_text().splitlines():
  s=l.split()
  if len(s)==4 and all(re.fullmatch('[0-9a-fA-F]+',v) for v in s[:2]):d[s[3]].append((int(s[0],16),int(s[1],16),s[2]))
for d in (A,D):
 for n in d:d[n].sort()
p=json.load(open(w/'pins39.json'));M={};rr={};ram=[];B=0x8000000
old=(oldroot/'result/binaries/AutoLab32.gba').read_bytes();new=newrom.read_bytes()
assert hashlib.sha256(old).hexdigest()=='268d80c441de0cc64fb05548a2299d42e4882bc9c56b19969afd2219f9909b4b'
assert hashlib.sha256(new).hexdigest()=='84a5168f87129620704f8615593c7d9c420fd0de98cad7aca1b9729369b271a0'
def add(a,b):
 assert a not in M or M[a]==b,(hex(a),hex(b),hex(M[a]));M[a]=b
for v in p['rom'].values():
 a=int(v['new'],16);n=v['symbol'];off=v['offset'];x=[x for x in A[n] if x[0]==a-off];assert len(x)==1 and len(A[n])==len(D[n]),(n,x);y=D[n][A[n].index(x[0])];assert x[0][1:]==y[1:] and off<y[1],(n,x,y);b=y[0]+off
 if off>1:assert old[a-off-B:a-B+2]==new[b-off-B:b-B+2],(n,a,b)
 add(a,b);rr[hex(a)]={'symbol':n,'offset':off,'new':hex(b),'size':y[1]}
for _,n,a,size,off,v in p['ram']:
 x=[x for x in A[n] if x[0]==a and x[1]==size];assert len(x)==1 and len(A[n])==len(D[n]),(n,x);y=D[n][A[n].index(x[0])];assert y[1:]==x[0][1:] and off<=y[1],(n,x,y);oldaddr=int(v,16);assert oldaddr==a+off;b=y[0]+off;add(oldaddr,b);ram.append([v,n,y[0],y[1],off,hex(b)])
for n in ('gPlayerParty','gEnemyParty','gMain','gObjectEvents','gPlayerAvatar','gTasks','gBattleMons','gPaletteFade','gBattleScripting','gPartyMenu','gDisplayedStringBattle','gGlobalScriptContext','sGlobalScriptContext','gTextFlags','gBattleCommunication','gBattlerPartyIndexes','gTrainerBattleParameter','sCurrentStartMenuActions','gBattleResources','gStringVar4','sSGDoubleReceipts','sSGReconstructionReceipt','sSGDoubleNotice','sMenu','gSideTimers','gSideStatuses','gFieldStatuses','gBattlerControllerFuncs','gLastMoves','gChosenMoveByBattler'):
 if len(A[n])==len(D[n])==1:
  a,size,_=A[n][0];b,t,_=D[n][0];assert size==t,(n,size,t)
  if 0x02000000<=a<0x04000000:
   for j in range(size):add(a+j,b+j)
for n in ('Route44_Text_CooltrainerfCybilSeen','sLevelCapFlagMap.1'):
 a,s,_=A[n][0];b,t,_=D[n][0];assert s==t and old[a-B:a-B+s]==new[b-B:b-B+t]
# Metadata base is a ROM-relative offset rather than a literal bus address.
a,s,_=A['gMovesInfo'][0];b,t,_=D['gMovesInfo'][0];assert s==t==72*936;assert all(old[a-B+i*72+8:a-B+i*72+14]==new[b-B+i*72+8:b-B+i*72+14] for i in range(936));add(a-B,b-B)
unknown=collections.defaultdict(set)
for f in (w/'host').iterdir():
 if f.suffix not in ('.c','.h','.py','.sh'):continue
 t=f.read_text()
 if f.name in ('historical_pins.py','patch22_pins.py'):
  name='MAP' if f.name=='historical_pins.py' else 'MAP22';m=re.search(r'(?m)^'+name+r' = (\{[^\n]*\})',t);mapping=ast.literal_eval(m[1]);t=t[:m.start(1)]+repr({k:M.get(v,v) for k,v in mapping.items()})+t[m.end(1):]
 else:
  for m in re.finditer(r'0[xX][0-9a-fA-F]+',t):
   a=int(m[0],16)
   if 0x08000000<=a<0x0a000000 and a not in M and a not in (0x08000000,0x08012025):unknown[f.name].add(hex(a))
  t=re.sub(r'(?<![\w])(?:(0[xX])([0-9a-fA-F]+)|([0-9a-fA-F]{7,8}))(?![0-9a-fA-F])',lambda m:(m[1] or '')+format(M[int(m[2] or m[3],16)],'0'+str(len(m[2] or m[3]))+'x') if int(m[2] or m[3],16) in M else m[0],t)
  t=t.replace(hashlib.sha256(old).hexdigest(),hashlib.sha256(new).hexdigest()).replace('SG_PATCH39_','SG_PATCH40_')
 (out/f.name).write_text(t)
for n in ('mgba-rom-test',):
 import shutil;shutil.copy2(w/'host'/n,out/n)
(w/'pins40.json').write_text(json.dumps({'rom':rr,'ram':ram,'symbols':{n:D[n][0][:2] for n in p['symbols']}},indent=2)+'\n')
print('ROM',len(rr),'RAM',len(ram),'changed ROM',sum(int(k,16)!=int(v['new'],16) for k,v in rr.items()),'changed RAM',sum(int(x[0],16)!=int(x[-1],16) for x in ram));print('unmapped ROM literals',dict(unknown))
