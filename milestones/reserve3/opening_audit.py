"""Extend only the lab response auditor after repin and before scenario.py."""
from pathlib import Path
import sys
path=Path(sys.argv[1] if len(sys.argv)>1 else 'candidate/lab/host/tactical_audit32.py')
s=path.read_text()
a="  if move in (577,409,141):need(after['turn']>0 and mask_known,'midbattle contact drain')"
b="""  # Clean dominant contact attack. No recovery credit is required. Recheck
  # both frames, the legal competing hit, the real partner and native notice.
  offensive=move in (409,141) and (after['turn']==0 or (
      u16(m,42)==u16(m,46) and u16(after['mons'][b^2],42)==u16(after['mons'][b^2],46)))
  if offensive:
   need(mask_known and r[phase]==3 and m[37+slot]>=3 and notice_match(after,b,move,target),'pressure receipt, PP, notice')
   def info(mid):return rom[MOVE_BASE+MOVE_SIZE*mid:MOVE_BASE+MOVE_SIZE*(mid+1)]
   row=info(move)
   need((u16(row,10)>>7,row[12]&127,row[16],row[22]&1,row[36])==(80 if move==141 else 75,100,0,1,50),'pressure power, accuracy, order and contact')
   ordinary=[u16(m,12+2*j) for j in range(4) if m[37+j] and not r[mask]&(1<<j) and j!=slot]
   need(any(metadata(rom,o)==(1,1,0) and info(o)[10]&31==1 and info(o)[16]==0 and info(o)[22]&1 and 0<(u16(info(o),10)>>7)*5<=(u16(row,10)>>7)*4 for o in ordinary),'pressure ordinary alternative')
   for z0 in (before,after):
    need(not z0['absent'] and not z0['field'] and not any(z0['side']) and all(alive(z0,i) and not u32(z0['mons'][i],84) and z0['mons'][i][24:31]==bytes([6]*7) for i in range(4)),'pressure live clean field')
    partner=z0['mons'][b^2]
    pp=[u16(partner,12+2*j) for j in range(4) if partner[37+j]]
    need(pp and all(metadata(rom,o)==(1,6,1) for o in pp),'pressure plain spread partner')
  elif move in (577,409,141):need(after['turn']>0 and mask_known,'midbattle contact drain')"""
assert s.count(a)==1
s=s.replace(a,b)
a="   if move in (141,409) and u16(snapshot['mons'][b],42)==u16(snapshot['mons'][b],46):"
assert s.count(a)==1
s=s.replace(a,"   if offensive:need(not absent and r[phase]==3 and mask_known,'pressure complete request')\n   elif"+a.split('if',1)[1])
path.write_text(s)
