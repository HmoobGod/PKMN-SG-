"""Group held battles by available reserves and repeatability across seeds."""
from pathlib import Path
import json, collections
P=Path(__file__).resolve().parent
base=P.parent/'p353'
def read(p):return json.loads(p.read_text())
summary=read(base/'summary353.json')
rows=read(P/'comparison.json')
groups=collections.defaultdict(list)
for case,orig in summary.items():
    if orig['status']!='HOLD':continue
    cfg=read(base/'cases'/(case+'.json'))
    records={cfg['seed']:(orig['status'],orig['party'])}
    for key,item in rows.items():
        name,seed=key.rsplit('-',1)
        if case!=name:continue
        r=item['after']
        if int(seed) in records:raise ValueError(key)
        records[int(seed)]=(r['status'],r['hp'])
    if len(records)<2:raise ValueError(case)
    wins=[seed for seed,(status,hp) in records.items() if status=='VICTORY']
    fallen={tuple(i for i,v in enumerate(hp) if v==0) for _,hp in records.values()}
    kind='seed-sensitive victory' if wins else ('same faint pattern' if len(fallen)==1 else 'variable faint pattern')
    group='reserve available' if len(cfg['player'])>2 else 'no reserve'
    groups[group+' / '+kind].append(dict(case=case,wins=wins,records=records))
for k,v in sorted(groups.items()):print(k,len(v))
(P/'groups.json').write_text(json.dumps(groups,indent=2,sort_keys=True))
