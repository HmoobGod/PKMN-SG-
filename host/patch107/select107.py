"""Explicit test-controller move and target selection, native menus only; no game policy or guest writes."""
import step,contextlib,io,sys,re,os,subprocess,pathlib
p=pathlib.Path.cwd();pid=int(subprocess.check_output(['pgrep','-f','^./mgba-rom-test -l 0 '+str(p/'test.gba')],text=True).strip());base=int(next(l for l in pathlib.Path(f'/proc/{pid}/maps').read_text().splitlines() if l.endswith(str(p/'bridge32.so')) and l.split()[2]=='00000000').split('-')[0],16)
sym={x.split()[-1]:int(x.split()[0],16) for x in subprocess.check_output(['nm','-an',str(p/'bridge32.so')],text=True).splitlines() if len(x.split())==3 and x.split()[-1]=='core'};fd=os.open(f'/proc/{pid}/mem',os.O_RDONLY)
def rd(a,n):b=os.pread(fd,n,a);assert len(b)==n;return b
def q(a):return int.from_bytes(rd(a,8),'little')
core=q(base+sym['core']);board=q(core+8);ew=q(board+0x28);iw=q(board+0x30)
def g(a,n=4):
 b=rd(ew+a-0x02000000,n) if 0x02000000<=a<=0x02040000-n else rd(iw+a-0x03000000,n) if 0x03000000<=a<=0x03008000-n else None
 assert b is not None;return int.from_bytes(b,'little')
def send(c):
 with contextlib.redirect_stdout(io.StringIO()):s,h,r=step.send(c)
 with open('native_commands.log','a') as f:f.write(c+' '+str(s)+'\n')
 return s
def pulse(k):send(f'native-step 1 {k}');send('native-step 12 0')
def view():
 res=g(0x02001c6c);ex=g(0x02001d2c);print('turn',g(0x02001d40,2),'exec',ex,'target',g(0x03002ecd,1));
 for b in range(4):
  m=0x02001ecc+152*b
  print(b,'cb',hex(g(0x03002e44+4*b)),'cmd',g(res+16+512*b,1),'mon',g(m,2),'hp',g(m+42,2),'moves',[g(m+12+2*i,2) for i in range(4)],'pp',[g(m+37+i,1) for i in range(4)],'action',g(0x02001e50+b,1),'cursor',g(0x02001e54+b,1))
def choose(b,slot,target):
 assert b in (0,2) and slot in range(4) and g(0x02001ab4)==0x800d and g(0x02001d2c)&(1<<b)
 cb=lambda:g(0x03002e44+4*b)
 if cb()==0x08065781:
  assert g(0x02001e50+b,1)==0; pulse(1)
 assert cb()==0x080647dd,hex(cb())
 cur=g(0x02001e54+b,1)
 if (cur^slot)&1:pulse(16 if slot&1 else 32)
 if (cur^slot)&2:pulse(128 if slot&2 else 64)
 assert g(0x02001e54+b,1)==slot and g(0x02001ecc+152*b+37+slot,1)>0
 pulse(1)
 if cb()==0x080642c9:
  assert target in (1,3) and g(0x02001ecc+152*target+42,2)>0
  for _ in range(4):
   if g(0x03002ecd,1)==target:break
   pulse(32)
  assert g(0x03002ecd,1)==target; pulse(1)
 elif cb() in (0x08063461,0x080632cd):pulse(1)
 elif cb()==0x080647dd:raise RuntimeError('native choice rejected')
 print('selected',b,slot,target); view()
if len(sys.argv)>1:choose(*map(int,sys.argv[1:]))
else:view()
step.screen()
