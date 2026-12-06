"""Verify observed Encore setup leads against the native X37 gLastMoves sample.
Read-only evidence refinement, NOT an Encore eligibility or damage predictor.
"""
from pathlib import Path
from collections import Counter
import json,struct,hashlib,re
p=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
index=json.loads((p/'midbattle183.json').read_text())
expected='8ffa723fe16e90293eb1f363a64af2bff3e9d3c5bae6f8fe54ea13ba49e92c76'
assert sha((p/'midbattle183.json').read_bytes())==expected
labs={'runs-182-base':'candidate181/lab','runs-182-test':'candidate182/lab','runs-183-base':'frost182/lab','runs-183-test':'candidate183/lab','runs-183-encore-base':'frost182/lab','runs-183-encore-test':'candidate182/lab'}
rows=[]
for run in index['runs']:
    if not any(d['encore_setup_leads'] for d in run['decisions']):continue
    lab=p/labs[run['group']]
    nm=(lab/'lab.nm').read_text()
    assert re.search(r'^02001df8 00000008 B gLastMoves$',nm,re.M)
    header=(lab/'host/tactical32.h').read_text()
    assert 'print_hex_bytes(guest(0x02001df8,8),8);puts("");' in header
    trace=(p/run['group']/run['case']/'session.log').read_bytes()
    assert sha(trace)==run['trace_sha256']
    native={}
    for line in trace.decode().splitlines():
        if not line.startswith('X37 '):continue
        fields=line.split();assert len(fields[-1])==16
        frame=int(fields[1]);assert frame not in native
        native[frame]=struct.unpack('<4H',bytes.fromhex(fields[-1]))
    for d in run['decisions']:
        for lead in d['encore_setup_leads']:
            last=native[d['frame']][lead['foe']]
            rows.append(dict(group=run['group'],case=run['case'],frame=d['frame'],turn=d['turn'],actor=d['actor'],foe=lead['foe'],witnessed=lead['move'],native_last=last,matches=last==lead['move'],live=d['live'],status=[s['status'] for s in d['states']]))
counts=Counter(str(r['live']) for r in rows)
print(json.dumps(dict(schema=1,source_sha256=expected,limitations='Samples can repeat between runs. A matching gLastMoves does not prove actual Encore eligibility or tactical benefit.',summary=dict(leads=len(rows),native_last_matches=sum(r['matches'] for r in rows),live_masks=dict(sorted(counts.items())),four_live_status_free=sum(r['live']==15 and not any(r['status']) for r in rows),four_live_with_status=sum(r['live']==15 and any(r['status']) for r in rows)),leads=rows),indent=2))
