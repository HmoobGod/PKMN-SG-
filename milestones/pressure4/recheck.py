"""Re-audit pre-hardening recordings with the stricter observer."""
from pathlib import Path
import sys,subprocess,json,hashlib
P=Path(__file__).resolve().parent
lab=P/'candidate/lab'
sys.path.insert(0,str(lab))
sys.path.insert(0,str(lab/'host'))
import scenario,tactical_audit32 as a
rom=(lab/'lab.gba').read_bytes()
assert __debug__
for key in sorted(json.loads((P/'results.json').read_text())):
 d=P/key
 old=(d/'tactical_audit32.py').read_text()
 if 'special move and PP continuity' in old:continue
 cfg=json.loads((d/'scenario.json').read_text())
 r=scenario.make_rom(rom,cfg)
 assert hashlib.sha256(r).hexdigest()==json.loads((d/'report.json').read_text())['rom_sha256']
 a.ROM_SHA=json.loads((d/"report.json").read_text())["rom_sha256"]
 assert ("ROM_SHA="+repr(a.ROM_SHA)) in old
 lines=subprocess.check_output(['zstd','-dc',d/'session.log.zst'],text=True).splitlines()
 assert json.loads(json.dumps(a.audit(lines,r)))==json.loads((d/'audit.json').read_text())
 print(key,'PASS')
