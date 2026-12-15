from pathlib import Path
import sys,hashlib
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='597c5f2334a17f6af721c6052dfa31812c1e8732411ed05f096dcfd2705bd472';assert not o.exists()
# An independent single-survivor scope, retaining every live-mon check.
a=s.index('static bool32 SG273ScopeWithSpeed(');b=s.index('static bool32 SG273ScopeEx(',a);scope=s[a:b].replace('SG273ScopeWithSpeed(bool32 replacement, u32 observedSlow)','SG318SingleScope(enum BattlerId foe)')
scope=scope.replace('if (SGDoubleLiveMask()!=15 || gBattlersCount!=4 || gAbsentBattlerFlags\n        || !SGDoubleScope(0) || !SGDoubleScope(2) || (!replacement && CountUsablePartyMons(1))','if ((foe!=1 && foe!=3) || SGDoubleLiveMask()!=(5|(1u<<foe)) || gBattlersCount!=4\n        || gAbsentBattlerFlags!=(1u<<(foe^2)) || gBattleMons[foe^2].hp\n        || gBattlerPartyIndexes[foe^2]>=PARTY_SIZE\n        || GetMonData(&gEnemyParty[gBattlerPartyIndexes[foe^2]],MON_DATA_HP)\n        || !SGDoubleScope(0) || !SGDoubleScope(2) || CountUsablePartyMons(1)')
scope=scope.replace('if (!SGDoubleGimmickAllowed(b)', 'if (b==(foe^2)) continue;\n        if (!SGDoubleGimmickAllowed(b)')
# Poison Point only on revealed enemy, contact prohibited on all moves. Keen Eye and Damp
# use previously contextualized semantics; no accuracy or damage boost credited.
scope=scope.replace('!(observedSlow==3 ? SG301ContextKnown(b) : SG247Known(b))','!SG318Known(b)')
scope=scope.replace('if (gBattleMons[b].statStages[j]!=DEFAULT_STAT_STAGE\n                && !((b&1) && gBattleMons[b].statStages[j]<DEFAULT_STAT_STAGE && ((observedSlow==TRUE && j==STAT_SPEED) || ((observedSlow==2 || observedSlow==3) && (j==STAT_ATK || j==STAT_SPATK))))) return FALSE;','if (gBattleMons[b].statStages[j]!=DEFAULT_STAT_STAGE) return FALSE;')
assert 'observedSlow' not in scope and 'replacement' not in scope
known='''/* Only revealed opposing contact poison, accuracy and explosion traits;
 * all admitted actions are noncontact, plain damage, no explosions. */
static bool32 SG318Trait(enum BattlerId b,enum Ability a)
{
    return SG247KnownTrait(b,a) || ((b&1) && (a==ABILITY_POISON_POINT || a==ABILITY_KEEN_EYE || a==ABILITY_DAMP));
}
static bool32 SG318Known(enum BattlerId b)
{
    if (!SG318Trait(b,gBattleMons[b].ability)) return FALSE;
    for (u32 i=0;i<ARRAY_COUNT(gBattleMons[b].innates);i++)
        if (!SG318Trait(b,gBattleMons[b].innates[i])
            || (gBattleMons[b].innates[i]!=ABILITY_NONE && !SG143Trait(b,gBattleMons[b].innates[i]))) return FALSE;
    return TRUE;
}
'''
a=s.index('static u32 SG317EmergencyReserve(');b=s.index('static u32 SG276Reserve(',a);f=s[a:b]
f=f.replace('SG317EmergencyReserve(enum BattlerId actor)','SG318EmergencyReserve(enum BattlerId actor)')
f=f.replace('enum BattlerId ally=actor^2;','enum BattlerId ally=actor^2,foe=SGDoubleLiveMask()==7?1:3;')
f=f.replace('!SG273Scope()', '!SG318SingleScope(foe)').replace('|| SG274SplitDirect(actor)', '')
f=f.replace('for (u32 f=1;f<4;f+=2)', 'for (u32 f=foe;f==foe;f+=4)')
f=f.replace('!allyLow[1] || !allyLow[3]', '!allyLow[foe]')
# Require strict two-round critical survival on partner, no statistical exception.
f=f.replace('|| (2*allyCrit>=gBattleMons[ally].hp && 2*risk>1000)', '|| 2*allyCrit>=gBattleMons[ally].hp')
# Single enemy: require combined lower KO; unlike two-foe certificate, independent
# solo KO is not necessary, but reserve must have meaningful independent answer.
# Require two-round critical upper budget for each owned mon and each can contribute
# >= half current foe HP; the combination has no future chip credit.
f=f.replace('if (!hit || hit+allyLow[f]<gBattleMons[f].hp) allowed=FALSE;', 'if (!hit || hit+allyLow[f]<gBattleMons[f].hp || hit<(gBattleMons[f].hp+1)/2 || allyLow[f]<(gBattleMons[f].hp+1)/2) allowed=FALSE;')
f=f.replace('if (!allowed || !solo || 2*cost>=hp)', 'if (!allowed || 2*cost>=hp)')
# Reserve still requires Ice Scales and nonweak typing; both independently budgeted.
# Keep all old selectors untouched and retain dual-foe emergency first.
s=s[:b]+known+scope+f+s[b:]
old='slot=SG308ResistantCompare(b,2);return slot<PARTY_SIZE?slot:SG317EmergencyReserve(b);';assert s.count(old)==1
s=s.replace(old,'''slot=SG308ResistantCompare(b,2);if (slot<PARTY_SIZE) return slot;
    slot=SG317EmergencyReserve(b);return slot<PARTY_SIZE?slot:SG318EmergencyReserve(b);''');o.write_text(s)
