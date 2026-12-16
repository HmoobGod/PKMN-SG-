"""Strict new absorb-family sampled receipt, retain all existing checks."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text();k=' elif move==45:\n';assert s.count(k)==1
s=s.replace(k,''' elif move in (71,72,202):
  need((effect,kind,cat)==(3,1,1) and after['count']==4 and r[phase]==3,'noncontact Grass drain exact metadata/phase3 receipt')
  need(target in (1,3) and owned(before,b^2) and owned(after,b^2) and identity(before,b^2)==identity(after,b^2),'drain partner/foe target')
  for snapshot in (before,after):
   need(snapshot['absent']==0 and all(alive(snapshot,i) for i in range(4)),'drain both foes alive')
   need(all(snapshot['positions'][i] in (1,3) and snapshot['controllers'][i]==3 for i in (1,3)),'drain opponent controllers')
   need(u16(snapshot['mons'][b],42)<u16(snapshot['mons'][b],46),'drain injured actor')
  need(all(identity(before,i)==identity(after,i) for i in (1,3)),'drain stable foes')
'''+k)
k=" if m not in SIDE and new['target']!=t:return []";assert s.count(k)==1
s=s.replace(k,''' if m in (71,72,202):
  out=[];a,z=old['mons'][b],new['mons'][b]
  if identity(old,b)!=identity(new,b) or not owned(old,b) or not owned(new,b):return []
  if new['target']==t and u16(n,42)<u16(o,42):out.append('target-HP-decrease:'+str(t))
  if new['target'] in (b,t) and u16(z,42)>u16(a,42) and u16(z,42)<=u16(z,46):out.append('HP-increase:'+str(b))
  return out
'''+k)
s=s.replace("e['move'] in (215,312,744,777) else e['target']","e['move'] in (215,312,744,777,71,72,202) else e['target']")
s=s.replace("if e['move'] in (744,777) else k))","if e['move'] in (744,777,71,72,202) else k))")
p.write_text(s)
