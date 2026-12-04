"""Independent enumerated probability checks (no emulator state)."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
from pathlib import Path
import json
from sg142_probability import critical_probability, hit_distribution, independent_pair, knockout_probability
checks = 0
for gen, stage in product(range(2,10), range(5)):
    p = critical_probability(gen, stage)
    expected = F((17,32,64,85,128)[stage],256) if gen==2 else F(1, ((24,8,2,1,1) if gen>=7 else (16,8,2,1,1) if gen==6 else (16,8,4,3,2))[stage])
    assert p == expected and critical_probability(gen,stage,blocked=True,forced=True)==0 and critical_probability(gen,stage,forced=True)==1
    checks += 3
rolls = [tuple(range(85,101)),tuple([0]*16),tuple([55]*8+[56]*8),tuple(range(156,172))]
for normal, crit, acc, chance in product(rolls,rolls,[F(0),F(3,4),F(9,10),F(1)],[F(0),F(1,24),F(1,8),F(1,2),F(1)]):
    d=hit_distribution(normal,crit,acc,chance)
    assert sum(d.values())==1;checks+=1
    # Enumerate accuracy/crit outcomes separately then accumulate rolls.
    ref=Counter()
    for hit, critical, i in product((False,True),(False,True),range(16)):
        ref[(crit if critical else normal)[i] if hit else 0]+=(acc if hit else 1-acc)*(chance if critical else 1-chance)/16
    assert d=={k:v for k,v in ref.items() if v};checks+=1
    for hp in (1,55,56,85,95,100,101,156,171,172):
        assert knockout_probability(d,hp)==sum(v for k,v in ref.items() if k>=hp);checks+=1
for a,b,aa,bb in product(rolls,rolls,[F(3,4),F(1)],[F(9,10),F(1)]):
    x=hit_distribution(a,a,aa,0);y=hit_distribution(b,b,bb,0);d=independent_pair(x,y)
    assert sum(d.values())==1;checks+=1
    for hp in (1,55,100,112,170,190,200,300):
        # Independent hit+roll outcomes: 16 outcomes + one miss per actor.
        ref=sum(pa*pb for da,pa in [(0,1-aa)]+[(v,aa/16) for v in a] for db,pb in [(0,1-bb)]+[(v,bb/16) for v in b] if da+db>=hp)
        assert knockout_probability(d,hp)==ref;checks+=1
normal=tuple(range(85,101));crit=tuple(range(128,152,  1))[:16]
# Illustrative input, NOT a native critical damage forecast.
a=hit_distribution(normal,crit,F(9,10),F(1,24));b=hit_distribution(normal,normal,1,0)
out={'scope':'exact rational probability arithmetic for supplied roll distributions; not native effective accuracy, critical damage, or live action-order resolver','checks':checks,'example':{'normal_only_KO_at95':str(knockout_probability(hit_distribution(normal,normal,1,0),95)),'with_miss_and_supplied_crit_branch':str(knockout_probability(a,95)),'independent_pair_KO_at190':str(knockout_probability(independent_pair(a,b),190))}}
Path('probability142-summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
