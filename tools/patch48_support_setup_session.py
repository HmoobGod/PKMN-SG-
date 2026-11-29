import os,sys,subprocess,time,hashlib,json,signal
from pathlib import Path
from save_preflight import inspect
from battle32_supervisor import PINS,spawn,stop,digest
from PIL import Image
root=Path(__file__).resolve().parent;os.chdir(root)
assert os.environ.get('SG_PATCH48_SUPPORT_SETUP_AUTHORIZED')=='yes'
assert all(digest(Path(n))==h for n,h in PINS.items())
assert inspect(Path('test.sav').read_bytes())['banks'][1]['counter']==103
assert not Path('setup.log').exists()
# Bounded single setup launch; only separate tool and disposable paths.
with open('setup.log','xb',buffering=0) as log,open('setup.err','xb') as err:
 p=spawn([str(root/'mgba-rom-test'),'-l','0',str(root/'test.gba')],stdin=subprocess.PIPE,stdout=log,stderr=err,env=dict(os.environ,LD_PRELOAD=str(root/'setup_bridge.so'),TEST_ROM=str(root/'test.gba'),TEST_SAVE=str(root/'test.sav')))
 try:
  deadline=time.monotonic()+240
  def receive(offset):
   while time.monotonic()<deadline and p.poll() is None:
    lines=Path('setup.log').read_bytes()[offset:].decode().splitlines()
    if lines and lines[-1].startswith('S '):
     row=lines[-1];Path('setup-state.txt').write_text(row+'\n');Image.frombytes('RGBA',(240,160),Path('setup-screen.rgba').read_bytes()).convert('RGB').resize((720,480)).save('setup-screen.png');return row
    time.sleep(.02)
   raise RuntimeError('no receipt or core stopped')
  def send(cmd):
   offset=Path('setup.log').stat().st_size;p.stdin.write((cmd+'\n').encode());p.stdin.flush();return receive(offset)
  r=receive(0)
  # Previously verified boot sequence, exact wait durations and callbacks.
  for cmd in ('120 0','1 8','120 0','600 0','1 8','120 0','1 1','120 0','1 1','120 0'):r=send(cmd)
  if r.split()[2]!='081d3d2d':raise RuntimeError('field admission')
  def pulse(key,wait=12):
   send(f'1 {key}');return send(f'{wait} 0')
  def state(r):
   q=r.split();return dict(cb=q[2],counter=int(q[3]),task=int(q[7]),menu=q[8],savecb=q[9],action=int(q[10]),yes=int(q[11]),slot=int(q[12]),dest=int(q[13]),partyaction=int(q[14]),party=int(q[15]),choose=int(q[16]),order=list(map(int,q[23:29])),sub=int(q[29]),subaction=int(q[30]),stage=int(q[31]))
  r=pulse(8,45)
  for _ in range(10):
   z=state(r)
   if z['menu']!='08262e9d':raise RuntimeError('start menu')
   if z['action']==1:break
   r=pulse(128)
  else:raise RuntimeError('no party action')
  r=pulse(1,80)
  for stage,(src,dst) in enumerate(((2,0),(4,1),(4,3))):
   for _ in range(8):
    z=state(r)
    if z['stage']!=stage or not z['party'] or not z['choose'] or z['partyaction']!=0:raise RuntimeError('choose scope')
    if z['slot']==src:break
    r=pulse(128 if z['slot']<src else 64)
   else:raise RuntimeError('source cursor')
   r=pulse(1,20)
   for _ in range(12):
    z=state(r)
    if not z['sub'] or z['slot']!=src:raise RuntimeError('submenu scope')
    if z['subaction']==1:break
    r=pulse(128)
   else:raise RuntimeError('switch absent')
   r=pulse(1,20)
   for _ in range(8):
    z=state(r)
    if not z['choose'] or z['partyaction']!=8 or z['slot']!=src:raise RuntimeError('switch scope')
    if z['dest']==dst:break
    r=pulse(128 if z['dest']<dst else 64)
   else:raise RuntimeError('destination cursor')
   r=pulse(1,100)
   if state(r)['stage']!=stage+1:raise RuntimeError('swap not witnessed')
   Path(f'party-after-{stage+1}.png').write_bytes(Path('setup-screen.png').read_bytes())
  r=pulse(2,100)
  # party closes to reopened start menu; use exact Save action.
  z=state(r)
  if z['cb']!='081d3d2d':raise RuntimeError('field return')
  if not z['task']:r=pulse(8,45)
  for _ in range(12):
   z=state(r)
   if z['menu']!='08262e9d':raise RuntimeError('save menu')
   if z['action']==5:break
   r=pulse(128)
  else:raise RuntimeError('save absent')
  r=pulse(1,100)
  for _ in range(10):
   z=state(r)
   if z['savecb']=='08262ce1' and z['yes']==0:break
   r=send('60 0')
  else:raise RuntimeError('save prompt')
  r=pulse(1,600)
  for _ in range(10):
   z=state(r)
   if z['counter']==104 and z['cb']=='081d3d2d' and not z['task']:break
   r=send('120 0')
  else:raise RuntimeError('save completion')
  send('export')
  p.stdin.write(b'quit\n');p.stdin.flush();p.wait(timeout=2)
 finally:
  stop(p);Path('setup-post-pins.json').write_text(json.dumps({n:digest(Path(n)) for n in PINS},indent=2));Path('setup-exit.txt').write_text(str(p.returncode))
