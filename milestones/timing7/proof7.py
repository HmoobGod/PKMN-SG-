"""Compare M6/M7 HP and moves before postbattle XP from controlled lab recordings."""
import json
import subprocess
import sys
from pathlib import Path

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P / 'final6b/candidate/lab/host'))
import tactical_audit32 as audit

def read(path):
    return json.loads(path.read_text())

def trace(folder):
    report = read(folder / 'report.json')
    assert not report['gaps'] and not report['nonneutral_samples']
    states = []
    lines = subprocess.check_output(['zstd','-dc',folder / 'session.log.zst'],text=True)
    for line in lines.splitlines():
        if not line.startswith('X32 '):
            continue
        row = audit.decode(line)
        if not all(audit.u16(m,46) for m in row['mons']):
            continue
        hp = tuple(audit.u16(m,42) for m in row['mons'])
        state = hp, row['party']
        if not states or states[-1][1] != state:
            states.append((row['turn'],state))
        if not (hp[1] or hp[3]):
            break
    assert states
    return report, states

def compare(key,extra=False):
    paths = [P / b / ('extra' if extra else '') / key for b in ('final6b','final7')]
    cfg = [read(d/'scenario.json') for d in paths]
    assert cfg[0] == cfg[1] and cfg[0]['seed'] == int(key.rsplit('-',1)[1])
    (old,x),(new,y) = [trace(d) for d in paths]
    assert x[0] == y[0]
    for k in ('initial','input_save_sha256'):
        assert old[k] == new[k]
    return old,new,x,y

if __name__ == '__main__':
    assert __debug__
    prefix = 'dragon-walrein-sealeo-'
    for seed in (198,199,200):
        key = prefix + str(seed)
        old,new,x,y = compare(key,seed != 198)
        a,b = x[-1][1][0],y[-1][1][0]
        for report,hp in ((old,a),(new,b)):
            assert hp[1] == hp[3] == 0
            won = report['status'] == 'VICTORY'
            assert won == bool(hp[0] and hp[2])
            assert won == any(' outcome 1 ' in s for s in report['outcome_receipts'])
        assert old['status'] == ('VICTORY' if seed == 200 else 'HOLD')
        assert new['status'] == ('HOLD' if seed == 198 else 'VICTORY')
        assert old['moves'][0] == [0,0,345,3] and new['moves'][0] == [0,0,202,3]
        if seed == 198:
            assert b[0] > a[0]
        print(key, 'pre-XP HP (player slots 0 and 2)',old['status'],a[::2],'->',new['status'],b[::2])
        print('  M6',old['moves'])
        print('  M7',new['moves'])
    others = sorted(set(read(P/'metrics6.json')['stops']) - {prefix+'198'})
    assert len(others) == 4
    for key in others:
        old,new,x,y = compare(key)
        assert old['status'] == new['status'] == 'HOLD',key
        assert old['moves'] == new['moves'] and old['pp_debits'] == new['pp_debits'],key
        assert x == y,key
        print(key,'unchanged moves, PP and',len(x),'HP/party states')
