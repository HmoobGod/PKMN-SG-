"""Admit a noncontact special drain in certified last-foe cleanup."""
import hashlib, sys
from pathlib import Path
parent, out = map(Path, sys.argv[1:])
assert hashlib.sha256(parent.read_bytes()).hexdigest() == '77f6d76827f7cb17939dfac256cfbf7aee0ab70f5b9ccb2de99c542e5e2f66dd'
source = parent.read_text()
start = source.index('static bool32 SG341DrainMode(enum BattlerId h,enum BattlerId target,enum Move m,bool32 midIce)\n{')
end = source.index('\n#endif', start)
rule = source[start:end]
def replace(old, new):
    global rule
    assert rule.count(old) == 1, old
    rule = rule.replace(old, new)
replace('bool32 cleanup=live!=15;', '''bool32 cleanup=live!=15;
    bool32 specialCleanup=cleanup && midIce && !physical && !contact;
    if (specialCleanup && gBattleMons[h].maxHP-gBattleMons[h].hp<gBattleMons[h].maxHP/4) return FALSE;''')
replace('!physical || !contact || midIce || (target!=1 && target!=3)', '(!specialCleanup && (!physical || !contact || midIce)) || (target!=1 && target!=3)')
replace('(midIce && (!SGTacticalTrait(1,ABILITY_ICE_SCALES)', '(midIce && !specialCleanup && (!SGTacticalTrait(1,ABILITY_ICE_SCALES)')
assert rule.count('(pressure || cleanup)')==2
rule=rule.replace('(pressure || cleanup)', '(pressure || (cleanup && physical))')
replace('if ((d>=gBattleMons[e].hp', '''/* Round the enemy's native special reduction upward. This is
             * only a veto against spending drain PP after a partner KO. */
            if (specialCleanup) d=(d+1)/2+2;
            if ((d>=gBattleMons[e].hp''')
out.write_text(source[:start] + rule + source[end:])
