from pathlib import Path
import sys,hashlib
p=Path(sys.argv[1]);s=p.read_text()
# Exact new status family only. All old branches and common receipt checks
# remain byte-for-byte. Growl must show full native mask+request, a real
# notice, both live foes with stable identity, and the native left anchor.
a=' elif move in SUPPORT:\n';assert s.count(a)==1
b=''' elif move==45:
  need((effect,kind,cat)==(15,6,2) and after['count']==4 and after['turn']==0 and r[phase]==3,'opening Growl exact metadata and complete request receipt')
  need(owned(before,b^2) and owned(after,b^2) and identity(before,b^2)==identity(after,b^2),'Growl partner identity')
  for snapshot in (before,after):
   need(snapshot['absent']==0 and all(alive(snapshot,i) for i in range(4)) and target==snapshot['positions'].index(1),'Growl both-live native anchor')
   need(all(snapshot['positions'][i] in (1,3) and snapshot['controllers'][i]==3 for i in (1,3)),'Growl opponent controllers')
  need(all(identity(before,i)==identity(after,i) for i in (1,3)),'Growl stable foe identities')
'''
s=s.replace(a,b+a)
p.write_text(s)
