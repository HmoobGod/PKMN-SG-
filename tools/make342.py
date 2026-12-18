from pathlib import Path
import hashlib,sys
src,out=map(Path,sys.argv[1:])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='c337ddd4335542a5adcb5eb4eab2972b9a937e094b917cc63767856c033f908b'
s=src.read_text()
def edit(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
k='static bool32 SG326Plain(enum BattlerId b,enum Move m,bool32 spread)'
edit(k,k.replace('SG326Plain','SG342Plain').replace('spread)','spread,bool32 fairy)'))
edit('!IsSoundMove(m) && GetMoveType(m)!=TYPE_FAIRY','!IsSoundMove(m) && (fairy || GetMoveType(m)!=TYPE_FAIRY)')
k='static bool32 SG326Scope(enum BattlerId h)'
edit(k,'''static bool32 SG326Plain(enum BattlerId b,enum Move m,bool32 spread)
{
    return SG342Plain(b,m,spread,FALSE);
}
'''+k)
for t in ['gBattleMons[b].ability','gBattleMons[b].innates[j]']:
 k=f'!(scopeMode==7 && SG340DrainQuiet(b,h,{t}))'
 edit(k,k+f' && !(scopeMode==9 && (SG336RQuiet(b,h,{t}) || ((b&1) && {t}==ABILITY_ICE_SCALES)))')
k='    if (!IsOnPlayerSide(h) || IsOnPlayerSide(target) || SGDoubleLiveMask()!=15\n        || gAbsentBattlerFlags || GetMoveEffect(m)!=EFFECT_ABSORB || !IsBattleMoveSpecial(m)'
edit(k,'''    bool32 contact=MoveMakesContact(m);
    /* Clean contact family. SG331ScopeMode also rejects items, stages,
     * field effects and uncertain order. Its ordinary quiet list alone
     * permits contact retaliation, so narrow every raw trait here. */
    if (contact) {
        if (!gBattleTurnCounter || GetMoveAbsorbPercentage(m)!=75
            || GetMoveType(m)!=TYPE_FAIRY || !IsOnPlayerSide(h)
            || midIce!=SGTacticalTrait(1,ABILITY_ICE_SCALES)
            || midIce!=SGTacticalTrait(3,ABILITY_ICE_SCALES)) return FALSE;
        for (u32 b=0;b<4;b++) for (u32 i=0;i<=ARRAY_COUNT(gBattleMons[b].innates);i++) {
            enum Ability t=i?gBattleMons[b].innates[i-1]:gBattleMons[b].ability;
            if (t==ABILITY_NONE) continue;
            if (b==h ? !SG336RQuiet(b,h,t) : (b&1)
                ? (t!=ABILITY_THICK_FAT && t!=ABILITY_SLUSH_RUSH && t!=ABILITY_WATER_VEIL && t!=ABILITY_ICE_SCALES)
                : (t!=ABILITY_CUTE_CHARM && t!=ABILITY_FORCE_RETURN && t!=ABILITY_OVERCOAT && t!=ABILITY_LIMBER
                   && t!=ABILITY_SAND_VEIL && t!=ABILITY_STRONG_JAW)) return FALSE;
        }
    }
'''+k)
edit('|| GetMoveType(m)!=TYPE_GRASS || GetMoveAbsorbPercentage(m)!=50','|| (!contact && (GetMoveType(m)!=TYPE_GRASS || GetMoveAbsorbPercentage(m)!=50))')
edit('|| MoveMakesContact(m) || IsSoundMove(m) || IsWindMove(m) || IsSlicingMove(m)\n        || GetMoveStrikeCount(m)>1 || GetMoveAdditionalEffectCount(m)','|| IsSoundMove(m) || IsWindMove(m) || IsSlicingMove(m)\n        || GetMoveStrikeCount(m)>1 || GetMoveAdditionalEffectCount(m)')
edit('SG331ScopeMode(h,midIce?8:7)','SG331ScopeMode(h,contact?9:midIce?8:7)')
edit('if (midIce && (!gBattleTurnCounter || !SG326Plain(h,gLastResultingMoves[h],FALSE)','if ((midIce || contact) && (!gBattleTurnCounter || !SG342Plain(h,gLastResultingMoves[h],FALSE,contact)')
edit('|| !SGTacticalTrait(1,ABILITY_ICE_SCALES) || !SGTacticalTrait(3,ABILITY_ICE_SCALES))) return FALSE;','|| (midIce && (!SGTacticalTrait(1,ABILITY_ICE_SCALES) || !SGTacticalTrait(3,ABILITY_ICE_SCALES))))) return FALSE;')
edit('min(low,gBattleMons[e].hp)/2)<gBattleMons[h].maxHP/16','min(low,gBattleMons[e].hp)*GetMoveAbsorbPercentage(m)/100)<gBattleMons[h].maxHP/16')
edit('!SG326Plain(h,o,FALSE) || GetMoveType(o)!=GetMoveType(m)','!SG342Plain(h,o,FALSE,contact) || GetMoveType(o)!=GetMoveType(m)')
edit('|| (midIce && (IsWindMove(o) || IsSlicingMove(o) || GetMovePower(o)>=GetMovePower(m)))','|| ((midIce || contact) && ((!contact && IsWindMove(o)) || IsSlicingMove(o) || GetMovePower(o)>=GetMovePower(m)))')
edit('|| low<(midIce?(u+1)/2+1:u) || gBattleMons[h].pp[j]<2','|| low<(contact?min(gBattleMons[e].hp,midIce?(u+1)/2+1:u):(midIce?(u+1)/2+1:u)) || gBattleMons[h].pp[j]<2')
edit('if (d>=gBattleMons[e].hp || !SGTacticalDamageRange(a,e,o,at,et).low)','''/* Only a strictly earlier drain can precede a lethal partner hit. */
            if ((d>=gBattleMons[e].hp && (!contact || SGTacticalRecoveryEarly(h,a,m,o)))
                || !SGTacticalDamageRange(a,e,o,at,et).low)''')
out.write_text(s)
