"""Read-only native Patch60 trace replay, never starts emulator."""
import json,sys
from pathlib import Path
from tactical_audit32 import decode,u16
from audit_x40 import audit_x40
from PIL import Image

def replay(root):
 root=Path(root); lines=(root/'session.log').read_text().splitlines(); xs={}; bs={}
 for line in lines:
  if line.startswith('X32 '):
   s=decode(line);assert s['frame'] not in xs;xs[s['frame']]=s
  elif line.startswith('B '):
   q=line.split();f=int(q[1]);assert f not in bs;bs[f]=[int(z,16) for z in q[2:]]
 assert list(xs)==list(range(1448,2342)) and all(not any(s['keys']) for s in xs.values())
 def hp(f):return [u16(m,42) for m in xs[f]['mons']]
 assert hp(2003)[0]==164 and hp(2004)[0]==0 and xs[2004]['current']==639
 assert hp(2196)==[0,0,236,172] and xs[2196]['current']==742
 assert xs[2158]['mons'][2][37]==10 and xs[2159]['mons'][2][37]==9
 assert xs[2341]['mons'][0][37:41]==bytes([10,15,5,10])
 # Native faint and EXP print commands, followed by native acknowledgement.
 assert bs[2261][32]==0x001a000f and bs[2262][32]!=0x001a000f
 for first,last,clear,command in [(2317,2322,2323,0x0009000f),(2325,2330,2331,0x0276000f)]:
  for f in range(first,last+1):
   v=bs[f];s=xs[f];assert v[79]==0x082e8a92 and v[92]==0x0809728d and v[31]==0x0806a76d and v[32]==command
   assert s['turn']==0 and s['absent']==1 and s['exec']==4 and s['notice']==xs[1953]['notice']
  assert xs[clear]['exec']==0
 assert xs[2339]['turn']==1 and xs[2341]['turn']==1 and hp(2341)==[0,191,236,172]
 assert 'MANUAL_REPLACEMENT_HOLD 2341 battler 0 controller 08062fd1 case 1' in lines
 assert xs[2341]['notice']==bytes(20)
 a=json.loads((root/'tactical32.json').read_text());assert len(a['responses'])==2 and len(a['pp_debits'])==1 and a['manual_holds']
 assert (root/'preflight32.json').read_bytes()==(root/'postflight32.json').read_bytes()
 assert json.loads((root/'supervisor.json').read_text())=={'reason':'driver-exit','driver':1,'core':0,'signals':[],'pins_unchanged':True}
 assert not (root/'error.log').read_bytes()
 rgba=(root/'screen.rgba').read_bytes();im=Image.open(root/'screen.png').convert('RGB')
 if im.size!=(240,160):im=im.resize((240,160),Image.Resampling.NEAREST)
 assert im.tobytes()==Image.frombytes('RGBA',(240,160),rgba).convert('RGB').tobytes()
 return dict(samples=len(xs),gaps=0,neutral=True,slowbro_faint=2004,dual_wingbeat_debit=2159,butterfree_faint=2196,faint_notice_advances=2262,individual_exp_first=2317,individual_exp_clear=2323,team_exp_first=2325,team_exp_clear=2331,exp_script_exit=2337,next_turn=2339,manual_replacement=2341,terminal_hp=hp(2341),slowbro_pp=list(xs[2341]['mons'][0][37:41]),corviknight_pp=list(xs[2341]['mons'][2][37:41]),x40=audit_x40(lines),pre_post_exact=True,screen_rgb_parity=True,limitations='Native EXP state completed; positive EXP amount not independently measured. No Heal Pulse, player replacement selection, or victory. No instruction-level proof.')
if __name__=='__main__':print(json.dumps(replay(sys.argv[1]),indent=2))
