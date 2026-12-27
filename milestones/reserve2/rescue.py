import subprocess,sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'candidate/lab/host'))
import tactical_audit32 as a
def read(d):return json.loads((d/'report.json').read_text())
def hp(z):return [a.u16(m,42) for m in z['mons']]
def analyze(d):
 k,seed=d.name.rsplit('-',1)
 parent=P.parent/('p353/candidate-'+k if seed=='198' else 'batch/'+d.name)
 r,t=read(parent),read(d)
 if t['status']!='VICTORY':return None
 assert r['status'] in ('HOLD','VICTORY') and r['initial']==t['initial']
 assert any('outcome 1 ' in msg for msg in t['outcome_receipts'])
 rows=[a.decode(l) for l in subprocess.check_output(['zstd','-dc',d/'session.log.zst'],text=True).splitlines() if l.startswith('X32 ')]
 slot=next(i for i in [0,2] if any(z['req'][i][0]==17 and z['ret'][i][:2]==bytes([32,2]) and a.receipt(z,i)[0][11]==5 for z in rows))
 switch=next(z for z in rows if z['req'][slot][0]==17 and z['ret'][slot][:2]==bytes([32,2]) and a.receipt(z,slot)[0][11]==5)
 chosen=next(z for z in rows if z['frame']>switch['frame'] and z['req'][slot][0]==21 and z['ret'][slot][:2]==bytes([33,2]))
 entry=next(z for z in rows if z['frame']>chosen['frame'] and z['party'][slot]==2 and a.u16(z['mons'][slot],0)==json.loads((d/'scenario.json').read_text())['player'][2]['species'])
 finish=next(z for z in rows if z['frame']>entry['frame'] and hp(z)[1]==hp(z)[3]==0 and hp(z)[slot] and hp(z)[slot^2])
 party=[0]*3
 party[slot//2]=hp(switch)[slot]
 party[(slot^2)//2]=hp(finish)[slot^2]
 party[2]=hp(finish)[slot]
 assert all(party)
 return dict(slot=slot,frames=[z['frame'] for z in (switch,chosen,entry,finish)],switch_hp=hp(switch),entry_hp=hp(entry),combat_hp=party,pp=[r['pp_debits'],t['pp_debits']],turn=finish['turn'])
