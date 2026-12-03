import step,contextlib,io,sys
from pathlib import Path
# Explicit waypoints, never writes guest memory; each requested tile is verified.
def send(c):
 with contextlib.redirect_stdout(io.StringIO()):s,h,r=step.send(c)
 with open('native_commands.log','a') as f:f.write(c+' '+str(s)+'\n')
 return s
s=send('inspect');m=(s['mapg'],s['mapn'])
for a in sys.argv[1:]:
 tx,ty=map(int,a.split(','));assert s['x']==tx or s['y']==ty
 while (s['x'],s['y'])!=(tx,ty):
  assert not s['lock'] and not s['in'] and (s['mapg'],s['mapn'])==m,s
  x,y=s['x'],s['y'];dx=tx-x;dy=ty-y;d=min(2,abs(dx or dy));k=16 if dx>0 else 32 if dx<0 else 128 if dy>0 else 64
  s=send(f'native-step {d*4} {k}');s=send('native-step 20 0')
  print(s['frame'],s['mapg'],s['mapn'],s['x'],s['y'],flush=True)
  if (s['mapg'],s['mapn'])!=m:sys.exit(0)
  assert (s['x'],s['y'])==(x+(d if dx>0 else -d if dx<0 else 0),y+(d if dy>0 else -d if dy<0 else 0)),s
step.screen()
