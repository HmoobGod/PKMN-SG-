from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
a="and after['turn']==0 and r[phase]==3,'opening Growl exact metadata and complete request receipt'";assert s.count(a)==1
s=s.replace(a,"and after['turn'] in (0,1) and r[phase]==3,'opening/first midbattle Growl exact metadata and complete request receipt'")
# For the new midbattle family, require actual prior audited spread debits
# from both owned slots and no earlier Growl, with stable battle identities.
a='     if r:events.append(r);pending[b]=r';assert s.count(a)==1
s=s.replace(a,'''     if r:
      if r['move']==45 and r['turn']==1:
       for v in (0,2):
        prior=[e for e in events if e['actor']==v and e['turn']==0 and e['res']==r['res']]
        need(len(prior)==1 and prior[0]['category']==1 and prior[0]['kind']==6 and prior[0]['effect']==1 and prior[0]['actor_identity']==identity(s,v),'midbattle Growl actual prior spread receipt')
        need(any(d['actor']==v and d['selection_frame']==prior[0]['frame'] and d['before']==d['after']+1 for d in debits),'midbattle Growl actual prior spread PP debit')
      events.append(r);pending[b]=r''')
p.write_text(s)
