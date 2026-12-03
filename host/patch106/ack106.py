"""Test-only explicit prompt acknowledgement; no menu choices. Stop at any other input state."""
import step,contextlib,io,re
from pathlib import Path
p=Path('session.log')
def latest_b():
 with p.open('rb') as f:
  f.seek(max(0,p.stat().st_size-2000000)); t=f.read().decode('ascii','replace')
 bs=re.findall(r'^B (\d+) ([0-9a-f ]+)$',t,re.M)
 return (int(bs[-1][0]),[int(x,16) for x in bs[-1][1].split()]) if bs else (0,[])
def send(c):
 with contextlib.redirect_stdout(io.StringIO()): s,h,r=step.send(c)
 with open('native_commands.log','a') as f:f.write(c+' '+str(s)+'\n')
 return s
s=send('inspect')
for i in range(30):
 if not s['in'] or s['outcome'] or s['flags']!=0x800d or s['cb']!=0x0808f91d: break
 t=s.get('talk',{});f,v=latest_b()
 if not v or v[0]!=0x800d:break
 exec=v[3]; active=[b for b in range(4) if exec&(1<<b)]
 if active and all(v[13+9*b+1]&255==15 for b in active) and t.get('printervalid') and t.get('pstate') in (2,3):
  print('ack native PRINTSTRING',s['frame'],v[2],active,flush=True);send('native-step 1 1');s=send('native-step 120 0')
 elif active and any(b in (0,2) and v[13+9*b+1]&255 in (17,19,21) for b in active): break
 else:s=send('native-step 120 0')
print('STOP',s['frame'],s['in'],s['outcome'],s.get('talk'), latest_b()[1][:4],flush=True);step.screen()
