"""Explicit disposable test waypoints. No guest writes; stop on trainer, unexpected movement, or unsafe battle."""
import sys,contextlib,io,step
from pathlib import Path

def send(c):
 with contextlib.redirect_stdout(io.StringIO()):s,h,r=step.send(c)
 with open('native_commands.log','a') as f:f.write(c+' '+str(s)+'\n')
 return s

def stable(s):
 for _ in range(8):
  if not any(s[k] for k in ('in','lock','transition','fade','task')):return s
  assert s['trainer']==0 and s['flags'] in (0,4),s
  s=send('native-step 300 0')
 raise RuntimeError(s)

def walk(points):
 s=stable(send('inspect'));m=(s['mapg'],s['mapn'])
 for tx,ty in points:
  assert s['x']==tx or s['y']==ty,s
  while (s['x'],s['y'])!=(tx,ty):
   x,y=s['x'],s['y'];dx=(tx>x)-(tx<x);dy=(ty>y)-(ty<y);k=16 if dx>0 else 32 if dx<0 else 128 if dy>0 else 64
   for _ in range(2):
    s=send(f'native-step 1 {k}');s=stable(send('native-step 12 0'))
    assert (s['mapg'],s['mapn'])==m,s
    if (s['x'],s['y'])==(x+dx,y+dy):break
    assert (s['x'],s['y'])==(x,y),s
   else:raise RuntimeError(('blocked',x,y,tx,ty))
  print('waypoint',s['frame'],tx,ty,flush=True)
 return s
if __name__=='__main__':
 try:walk([tuple(map(int,a.split(','))) for a in sys.argv[1:]])
 finally:step.screen()
