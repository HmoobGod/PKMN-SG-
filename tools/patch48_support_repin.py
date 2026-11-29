"""Recreate the separate Patch48 counter104 observer source overlay.
Run on a fresh extracted original Patch48 observer host directory, NOT the original.
The native setup tool and exact tested patch are in the private setup evidence archive.
No ROM compilation, save edits, or emulator execution.
"""
from pathlib import Path
import re
import hashlib
import sys

root = Path(sys.argv[1])
old = '32a0beca8d612b7bd19acccc94c001baa43656da12504833672cbf8bf467f413'
new = '545fb99f7b7a97d2c90e5d4764cc292d8317d73c9b323148f2ce3e7135d1ab02'
old_bridge = 'f11ec134ded4a23b21ff61aa83d0b9667efbd5a854cd6fc5455de16dde54c78c'
new_bridge = 'c4ccfd906f0ae92d76490f001a8b9cb33e644c15888cd3d3640057d8bc87fb13'
assert old in (root/'battle32_supervisor.py').read_text()
assert hashlib.sha256((root/'bridge32.so').read_bytes()).hexdigest() == old_bridge
files = ['admission.h','bridge.c','owner_select.h','replacement_probe.h','trainer_continue.h','step.py','battle32_supervisor.py','test_guard.c','test_talk.c','test_bridge.c','test_replacement_probe.c']
for name in files:
    p = root/name
    s = re.sub(r'\b(103|104)\b', lambda m: str(int(m.group())+1), p.read_text())
    p.write_text(s.replace(old,new))
for name in ['bridge.c','battle32_driver.py','battle32_supervisor.py','test_battle32_preflight.py']:
    p = root/name
    p.write_text(p.read_text().replace('SG_PATCH48_TACTICAL_NATIVE_AUTHORIZED','SG_PATCH48_SUPPORT_NATIVE_AUTHORIZED'))
p = root/'battle32_supervisor.py'
p.write_text(p.read_text().replace(old_bridge,new_bridge))
print('Source overlay prepared. Reuse the exact archived bridge, or compile and verify its digest before admission.')
