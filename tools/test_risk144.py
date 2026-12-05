"""Extract Patch144 risk normalization and ordering; verify integer weights.
Not a native damage or enemy target-selection oracle."""
from pathlib import Path
import ctypes as C, subprocess, tempfile, json, re
from fractions import Fraction
from itertools import product
P=Path(__file__).resolve().parent
src=(P/'candidate/battle_util129.c').read_text()
a=src.index('static u32 SG144RiskUnits(');b=src.index('static u32 SG144ScreenPlanRisk(',a)
rank=re.search(r'return max\(risks\[0\], risks\[1\]\) \* 10001 \+ min\(risks\[0\], risks\[1\]\);',src).group()
code='''#include <stdint.h>
typedef uint32_t u32;
#define SG138_ROLL_COUNT 16
#define max(a,b) ((a)>(b)?(a):(b))
#define min(a,b) ((a)<(b)?(a):(b))
struct SG143Odds { u32 numerator, denominator; };
'''+src[a:b]+'''\nu32 units(u32 w,u32 d){return SG144RiskUnits(w,(struct SG143Odds){0,d});}
u32 order(u32 x,u32 y){u32 risks[2]={x,y};'''+rank+'}\n'
(P/'risk144-extracted.c').write_text(code)
count=0
with tempfile.TemporaryDirectory() as tmp:
 so=Path(tmp)/'risk.so';subprocess.run(['cc','-shared','-fPIC','-O2',str(P/'risk144-extracted.c'),'-o',str(so)],check=True)
 c=C.CDLL(str(so));U=C.c_uint32;c.units.argtypes=c.order.argtypes=[U,U];c.units.restype=c.order.restype=U
 for den in (1,2,3,4,8,16,24,256):
  total=100*16*den
  for w in sorted({0,1,total-1,total,total+1,*range(0,total,max(1,total//1024))}):
   f=Fraction(min(w,total)*10000,total);expected=-(-f.numerator//f.denominator)
   assert c.units(w,den)==expected,(w,den,expected);count+=1
 for den in (0,257,2**32-1):assert c.units(0,den)==10000;count+=1
 values=[0,1,2,41,417,900,1000,3334,5000,8750,9000,9999,10000]
 pairs=list(product(values,repeat=2))
 for x,y in pairs:
  assert c.order(x,y)==max(x,y)*10001+min(x,y);count+=1
 for (a,b),(d,e) in product(pairs,repeat=2):
  lhs=tuple(sorted((a,b),reverse=True));rhs=tuple(sorted((d,e),reverse=True))
  assert (c.order(a,b)<c.order(d,e))==(lhs<rhs);count+=1
out={'scope':'extracted C ceil risk units and lexicographic worst-victim/other-victim ordering; target probabilities and damage inputs not resolved by this test','checks':count}
(P/'risk144-summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
