"""Evaluate a physical drain as early offense when a hurt ally acts late."""
import hashlib,sys
from pathlib import Path
p,q=map(Path,sys.argv[1:])
assert hashlib.sha256(p.read_bytes()).hexdigest()=='2abbba7bba44dda820a9d1887cf759b0b5583691e4ca8d173226c1be510a9ac5'
s=p.read_text()
def edit(k,v):
 global s
 assert s.count(k)==1,k
 s=s.replace(k,v)
k='    bool32 contact=MoveMakesContact(m), physical=IsBattleMovePhysical(m);'
edit(k,k+'''
    /* No healing value at full HP. Only consider early damage if our
     * partner has already taken damage and cannot reliably move first.
     * All existing contact, prior action and full critical checks apply. */
    bool32 pressure=physical && contact && gBattleMons[h].hp==gBattleMons[h].maxHP;
    if (pressure && (gBattleMons[h^2].hp>=gBattleMons[h^2].maxHP
        || !SGTacticalTrait(1,ABILITY_ICE_SCALES) || !SGTacticalTrait(3,ABILITY_ICE_SCALES)))
        return FALSE;''')
edit('|| gBattleMons[h].hp>=gBattleMons[h].maxHP || IsHealBlockPreventingMove(h,m)','|| (!pressure && gBattleMons[h].hp>=gBattleMons[h].maxHP) || IsHealBlockPreventingMove(h,m)')
edit('if (e==target && min(gBattleMons[h].maxHP-gBattleMons[h].hp,min(low,','if (!pressure && e==target && min(gBattleMons[h].maxHP-gBattleMons[h].hp,min(low,')
k='            ordinary=TRUE;\n        }\n        /* Every live PP-backed partner'
edit(k,'''            /* Require a material gain on either target, even comparing
             * the lowest drain roll with the best plain hit. */
            if (pressure && min(low,gBattleMons[e].hp)<2*u) return FALSE;
'''+k)
k='            /* A fast spread partner already threatens a joint finish.'
edit(k,'''            if (pressure && (GetMoveTarget(o)!=TARGET_BOTH || SG274BeforeFoe(a,e,o))) return FALSE;
'''+k)
k='    return peak[0]<gBattleMons[0].hp && peak[2]<gBattleMons[2].hp;\n}\n\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest'
edit(k,'''    /* Immediate survival is mandatory. Preserve scarce PP unless two
     * rounds at the independent critical ceiling threaten the ally. */
    if (pressure && 2*peak[a]<gBattleMons[a].hp) return FALSE;
'''+k)
q.write_text(s)
