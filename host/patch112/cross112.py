"""Test-only explicit crossing, observes native facing and uses ordinary keys."""
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):import objects109 as o
import route112 as r
s=r.send('inspect');assert (s['mapg'],s['mapn'],s['x'],s['y'],s['counter'])==(24,31,31,14,124) and not s['lock']
a=0x020033f0+9*36
assert o.g(a+8,1)==1 and (o.g(a+16,2)-7,o.g(a+18,2)-7)==(36,13)
old=o.g(a+24,1)&15
for i in range(100):
 s=r.send('native-step 2 0');assert not s['lock']
 f=o.g(a+24,1)&15
 if f!=old:
  print('native facing change',s['frame'],old,f,flush=True)
  with open('facing112.log','a') as log:log.write(f"{s['frame']} {old} {f}\n")
 if old==3 and f==1:break
 old=f
else:raise RuntimeError('No new down-facing transition')
s=r.send('native-step 8 64');print(s['frame'],s['x'],s['y'],s['lock']);assert not s['lock'] and (s['x'],s['y'])==(31,12),s
s=r.send('native-step 8 64');print(s['frame'],s['x'],s['y'],s['lock']);assert not s['lock'] and (s['x'],s['y'])==(31,10),s
r.send('native-step 20 0')
