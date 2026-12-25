from pathlib import Path
s=Path('../p353/battle_util353.c').read_text()
def change(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
change('if (pressure && (gBattleMons[h^2].hp>=gBattleMons[h^2].maxHP','''/* Early pressure experiment. Require dominance on both targets,
     * no healing credit, full critical survival and an intact spread partner. */
    bool32 opening=pressure && !gBattleTurnCounter && live==15 && !midIce;
    if (pressure && !opening && (gBattleMons[h^2].hp>=gBattleMons[h^2].maxHP''')
change('if (!gBattleTurnCounter || !IsOnPlayerSide(h)) return FALSE;\n        /* Ice Scales','if ((!opening && !gBattleTurnCounter) || !IsOnPlayerSide(h)) return FALSE;\n        /* Ice Scales')
change('if ((midIce || contact) && (!gBattleTurnCounter','if (!opening && (midIce || contact) && (!gBattleTurnCounter')
change('if ((pressure || (cleanup && physical)) && min(low,gBattleMons[e].hp)<2*u)', 'if (opening ? (low*4<5*u || gBattleMons[e].hp<=u) : ((pressure || (cleanup && physical)) && min(low,gBattleMons[e].hp)<2*u))')
change('GetMoveTarget(o)!=TARGET_BOTH || SG274BeforeFoe(a,e,o)', 'GetMoveTarget(o)!=TARGET_BOTH || (!opening && SG274BeforeFoe(a,e,o))')
change('if (physical && e==target && GetMoveTarget(o)==TARGET_BOTH','if (!opening && physical && e==target && GetMoveTarget(o)==TARGET_BOTH')
change('if (pressure && 2*peak[a]<gBattleMons[a].hp)', 'if (pressure && 2*peak[a]<gBattleMons[a].hp && (!opening || 2*peak[h]<gBattleMons[h].hp))')
change("if (!IsOnPlayerSide(h) || IsOnPlayerSide(target) \n        || GetMoveEffect(m)!=EFFECT_ABSORB", """if (opening) {
        bool32 enough=FALSE;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (gBattleMons[h].moves[j]==m && gBattleMons[h].pp[j]>=3) enough=TRUE;
        if (!enough) return FALSE;
    }
    if (!IsOnPlayerSide(h) || IsOnPlayerSide(target)
        || GetMoveEffect(m)!=EFFECT_ABSORB""")
Path('battle_util.c').write_text(s)
