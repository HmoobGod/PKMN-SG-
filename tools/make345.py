"""Evaluate safe physical recovery in the two-versus-one cleanup phase."""
from pathlib import Path
import hashlib,sys
src,out=map(Path,sys.argv[1:])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='9db0ca197a5161569b6de0bee67d40ecdc38834d31e5808c595790b265dc6b6b'
s=src.read_text()
start=s.index('static bool32 SG341DrainMode(enum BattlerId h,enum BattlerId target,enum Move m,bool32 midIce)\n{')
end=s.index('\n#endif',start)
t=s[start:end]
def edit(k,v):
 global t
 assert t.count(k)==1,k
 t=t.replace(k,v)
k='    bool32 contact=MoveMakesContact(m), physical=IsBattleMovePhysical(m);'
edit(k,k+'''
    /* A resolved KO in a double battle. SG331ScopeMode independently
     * requires no reserves, no switch and a settled absent slot.
     * Never credit the empty slot as a target or source of damage. */
    u8 live=SGDoubleLiveMask();
    bool32 cleanup=live!=15;
    if (cleanup) {
        if (!physical || !contact || midIce || (target!=1 && target!=3)
            || live!=(5u|(1u<<target)) || gAbsentBattlerFlags!=(1u<<(target^2))
            || gBattleMons[target^2].hp || gBattleMons[h].hp>=gBattleMons[h].maxHP
            || !SGTacticalTrait(target,ABILITY_ICE_SCALES)) return FALSE;
    } else if (gAbsentBattlerFlags) return FALSE;''')
edit('            enum Ability t=i?', '            if (cleanup && b==(target^2)) continue;\n            enum Ability t=i?')
edit('|| SGDoubleLiveMask()!=15\n        || gAbsentBattlerFlags || GetMoveEffect(m)!=EFFECT_ABSORB','\n        || GetMoveEffect(m)!=EFFECT_ABSORB')
edit('        enum Type et[3];','        if (cleanup && e!=target) continue;\n        enum Type et[3];')
edit('if (pressure && min(low,gBattleMons[e].hp)<2*u)','if ((pressure || cleanup) && min(low,gBattleMons[e].hp)<2*u)')
edit('if (pressure && (GetMoveTarget(o)!=TARGET_BOTH','if ((pressure || cleanup) && (GetMoveTarget(o)!=TARGET_BOTH')
out.write_text(s[:start]+t+s[end:])
