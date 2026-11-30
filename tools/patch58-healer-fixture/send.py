import os,time,sys
from pathlib import Path
from PIL import Image
for cmd in sys.argv[1:]:
 off=Path('setup.log').stat().st_size
 fd=os.open('cmd',os.O_WRONLY|os.O_NONBLOCK)
 os.write(fd,(cmd+'\n').encode());os.close(fd)
 if cmd=='quit':break
 for n in range(400):
  b=Path('setup.log').read_bytes()[off:]
  if b.endswith(b'\n') and b.splitlines()[-1:].pop().startswith(b'S '):
   print(b.decode().strip());break
  if Path('setup.err').stat().st_size:raise RuntimeError(Path('setup.err').read_text())
  time.sleep(.025)
 else:raise RuntimeError('no receipt')
Image.frombytes('RGBA',(240,160),Path('setup-screen.rgba').read_bytes()).convert('RGB').resize((720,480),Image.Resampling.NEAREST).save('setup-screen.png')
