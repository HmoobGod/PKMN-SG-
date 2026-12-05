"""Index natural midbattle decisions from existing native laboratory traces.
No writes to battle state, ROM, save, or emulator. A witnessed PP debit plus
current move/attacker is evidence of use, not proof of the native gLastMoves.
Never infer unseen choices, actual Encore eligibility, or replayability.
"""
from pathlib import Path
import argparse, hashlib, importlib.util, json

def load(path):
    spec=importlib.util.spec_from_file_location('audit',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def index(run):
    a=load(run/'tactical_audit32.py')
    report=json.loads((run/'report.json').read_text()); audit=json.loads((run/'audit.json').read_text())
    rows=[a.decode(l) for l in (run/'session.log').read_text().splitlines() if l.startswith('X32 ')]
    assert len(rows)==audit['samples']==report['samples'] and not audit['gaps'] and not audit['nonneutral_samples']
    assert all(not any(r['keys']) for r in rows)
    assert all(y['frame']==x['frame']+1 for x,y in zip(rows,rows[1:]))
    resp={}
    for e in audit['responses']:
        resp.setdefault(e['frame'],[]).append(e)
    last={}; decisions=[]; witnessed=[]; prev=None
    for r in rows:
        for foe in (1,3):
            if not a.alive(r,foe) or (prev is not None and (not a.alive(prev,foe) or a.identity(r,foe)!=a.identity(prev,foe))):last.pop(foe,None)
            if prev is None or not a.alive(r,foe) or not a.alive(prev,foe) or a.identity(r,foe)!=a.identity(prev,foe) or r['res']!=prev['res']:continue
            old,new=prev['mons'][foe],r['mons'][foe]
            slots=[j for j in range(4) if old[37+j]>new[37+j] and a.u16(old,12+2*j)==a.u16(new,12+2*j)!=0]
            if len(slots)!=1:
                if slots:last.pop(foe,None)
                continue
            j=slots[0];move=a.u16(new,12+2*j)
            # Require adjacent native execution context for this exact actor/move.
            if not any(x['attacker']==foe and x['current']==move for x in (prev,r)):
                last.pop(foe,None);continue
            e={'frame':r['frame'],'turn':r['turn'],'identity':list(a.identity(r,foe)),'move':move,'slot':j,'pp_before':old[37+j],'pp_after':new[37+j]}
            last[foe]=e;witnessed.append({'actor':foe,**e})
        if r['turn'] and r['frame'] in resp:
            for e in resp[r['frame']]:
                actor=e['actor']; ally=actor^2
                if not a.alive(r,actor):continue
                states=[]
                for b in range(4):
                    if not a.alive(r,b):continue
                    m=r['mons'][b];states.append({'battler':b,'identity':list(a.identity(r,b)),'hp':a.u16(m,42),'max_hp':a.u16(m,46),'status':a.u32(m,84),'stages':list(m[24:32]),'moves':[a.u16(m,12+2*j) for j in range(4)],'pp':list(m[37:41])})
                own=r['mons'][actor];available=[a.u16(own,12+2*j) for j in range(4) if own[37+j]]
                prior=[{'foe':f,**v} for f,v in sorted(last.items()) if a.alive(r,f) and v['turn']<r['turn'] and v['identity']==list(a.identity(r,f)) and v['frame']<r['frame']]
                setup=[v for v in prior if v['move'] in (14,417,347,349)] if 227 in available else []
                wounded=next((x for x in states if x['battler']==ally and x['hp']*2<=x['max_hp']),None)
                decisions.append({'frame':r['frame'],'turn':r['turn'],'actor':actor,'selected':e['move'],'target':e['target'],'live':sum(1<<x['battler'] for x in states),'states':states,'prior_enemy_paid_moves':prior,'encore_setup_leads':setup,'wounded_ally_heal_lead':bool(wounded and any(m in available for m in (505,629,719)))})
        prev=r
    return {'case':run.name,'group':run.parent.name,'trace_sha256':sha(run/'session.log'),'report_sha256':sha(run/'report.json'),'status':report['status'],'witnessed_enemy_paid_moves':witnessed,'decisions':decisions}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('groups',nargs='+',type=Path);args=p.parse_args()
    runs=[];excluded=[]
    for group in args.groups:
        for d in sorted(group.iterdir()):
            if not d.is_dir():continue
            if not all((d/f).is_file() for f in ('report.json','audit.json','session.log','tactical_audit32.py')):excluded.append(str(d));continue
            runs.append(index(d))
    decisions=[d for r in runs for d in r['decisions']]
    print(json.dumps({'schema':1,'limitations':'Read-only sampled decision index. PP debit/actor/current-move match is not gLastMoves or native eligibility proof. No forced moves or state replay. Wounded and setup leads are opportunities for investigation, not tactical admissions.','summary':{'runs':len(runs),'excluded':len(excluded),'midbattle_decisions':len(decisions),'enemy_paid_moves':sum(len(r['witnessed_enemy_paid_moves']) for r in runs),'encore_setup_leads':sum(bool(d['encore_setup_leads']) for d in decisions),'wounded_ally_heal_leads':sum(d['wounded_ally_heal_lead'] for d in decisions)},'excluded':excluded,'runs':runs},indent=2))
