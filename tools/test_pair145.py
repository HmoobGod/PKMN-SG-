from pathlib import Path
import ctypes as C, subprocess, tempfile, json, random
from fractions import Fraction as F
from itertools import product
from sg142_probability import hit_distribution, independent_pair, knockout_probability
P=Path(__file__).resolve().parent
s=(P/'candidate/battle_util129.c').read_text()
a=s.index('struct SG145HitDist {');b=s.index('static bool32 SG145PassiveTrait(',a)
code='#include <stdint.h>\ntypedef uint32_t u32; typedef uint64_t u64;\n'+s[a:b]+'''\nu32 pair(const struct SG145HitDist *a, const struct SG145HitDist *b,u32 hp){return SG145PairKOUnits(a,b,hp);}\n'''
(P/'pair145-extracted.c').write_text(code)
class Dist(C.Structure):_fields_=[('damage',C.c_uint32*33),('mass',C.c_uint32*33),('total',C.c_uint32)]
def make(n,c,acc,cn,cd):
 d=Dist();d.damage[:]=[0]+list(n)+list(c);d.mass[:]=[(100-acc)*16*cd]+[acc*(cd-cn)]*16+[acc*cn]*16;d.total=1600*cd
 return d,hit_distribution(n,c,F(acc,100),F(cn,cd))
rng=random.Random(145);checks=0
with tempfile.TemporaryDirectory() as tmp:
 so=Path(tmp)/'pair.so';subprocess.run(['cc','-shared','-fPIC','-O2',str(P/'pair145-extracted.c'),'-o',str(so)],check=True)
 lib=C.CDLL(str(so));lib.pair.argtypes=[C.POINTER(Dist),C.POINTER(Dist),C.c_uint32];lib.pair.restype=C.c_uint32
 profiles=[]
 for base,acc,(cn,cd) in product([0,25,85,130,65535],[0,75,90,95,100],[(0,1),(1,24),(1,8),(1,2),(1,1),(17,256)]):
  n=[base*i//100 for i in range(85,101)];c=[min(65535,3*base*i//200) for i in range(85,101)];profiles.append(make(n,c,acc,cn,cd))
 for i in range(1000):
  a,x=profiles[rng.randrange(len(profiles))];b,y=profiles[rng.randrange(len(profiles))];d=independent_pair(x,y)
  assert sum(d.values())==1;checks+=1
  for hp in [1,25,85,100,144,150,190,250,65535,131070,131071]:
   f=knockout_probability(d,hp)*10000
   expected=f.numerator//f.denominator
   assert lib.pair(C.byref(a),C.byref(b),hp)==expected,(hp,expected)
   assert lib.pair(C.byref(b),C.byref(a),hp)==expected;checks+=2
 for a,x in profiles:
  assert lib.pair(C.byref(a),C.byref(a),0)==0;checks+=1
 out={'scope':'extracted C joint weighted KO chance conditional on both reaching unchanged target; first-hit KO absorbs all later branches; native damage inputs and RNG independence not proven by arithmetic','checks':checks,'profiles':len(profiles)}
 (P/'pair145-summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
