"""Read-only native flash and field receipt from the pinned disposable emulator.
_ GBACoreSavedataClone at 0x673a0 calls GBASavedataClone with board+0x4a0;
its flash128 path copies 0x20000 bytes from savedata.data (+8). No guest writes.
"""
import contextlib,io,json,hashlib,sys,pathlib
with contextlib.redirect_stdout(io.StringIO()): import objects109 as o
from save_preflight import inspect
p=pathlib.Path.cwd(); s=o.send('inspect'); sb=o.g(0x030040c4); flag=lambda f:bool(o.g(sb+0x1898+f//8,1)&(1<<(f%8)));var=lambda v:o.g(sb+2*(v-0x325f),2)
party=o.rd(o.ew+0x390f8,576)
r={'frame':s['frame'],'map':[s['mapg'],s['mapn']],'position':[s['x'],s['y']],'counter':s['counter'],'state':var(0x405f),'badge_count':var(0x4090),'quiz_errors':var(0x4080),'badges':[flag(0x500+1164+7+i) for i in range(8)],'prior_flags':{hex(f):flag(f) for f in [0x657,0x64d,0x86f,0x3d5,0xa46,0xa47,0xa48,0xa49,0x53a,0x649,0x6ec,0x700,0x71d,0x4f7,0x500+470]},'party_sha256':hashlib.sha256(party).hexdigest(),'party_hp':[(int.from_bytes(party[i+82:i+84],'little'),int.from_bytes(party[i+84:i+86],'little')) for i in range(0,576,96)],'rival':var(0x40de),'ice_path':var(0x4084),'gym_state':var(0x407f)}
assert s['valid'] and not any(s[k] for k in ('in','transition','fade','lock','task')) and not s['talk']['keys'] and not s['talk']['activeprinters'] and s['counter']==121 and s['party']==6
assert r['map']==[24,32] and r['position']==[6,10] and r['state']==3 and r['badge_count']==8 and r['quiz_errors']==0 and all(r['badges']) and not r['prior_flags'][hex(0x500+470)] and all(v for k,v in r['prior_flags'].items() if k!=hex(0x500+470))
assert o.g(0x03005af4)==121 and int.from_bytes(o.rd(o.board+0x4a0,4),'little')==3
ptr=o.q(o.board+0x4a8); data=o.rd(ptr,131072); assert data==o.rd(ptr,131072)
a=inspect(data);assert a['verdict']=='structural_pass' and a['selected_bank']==1 and a['banks'][1]['counter']==121 and a['banks'][0]['counter']==120
prev=pathlib.Path(sys.argv[1]).read_bytes();old=inspect(prev)['banks'][0];new=a['banks'][1];assert old['box_record_sha256']==new['box_record_sha256'] and old['fusion_records_sha256']==new['fusion_records_sha256'];assert data[:14*4096]==prev[:14*4096] and data[28*4096:29*4096]==prev[28*4096:29*4096] and data[30*4096:31*4096]==prev[30*4096:31*4096]
assert new['map']==r['map'] and new['position']==r['position'];assert [hashlib.sha256(party[i:i+96]).hexdigest() for i in range(0,576,96)]==[q['record_sha256'] for q in new['party']]
r['flash_sha256']=a['sha256'];r['prior_bank_exact']=True;r['pc_fusion_exact']=True;r['flash_double_read']=True
pathlib.Path(sys.argv[2]).write_bytes(data);pathlib.Path('readback110.json').write_text(json.dumps(r,indent=2));pathlib.Path('audit121.json').write_text(json.dumps(a,indent=2));print(json.dumps(r,indent=2))
