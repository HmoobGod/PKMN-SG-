from pathlib import Path
import sys,hashlib
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='c54a93472a718e13e3d057f7bf18721ec655ced574f93db96f508117b8fbf2d4';assert not o.exists()
a=s.index('static bool32 SG318SingleScope(');b=s.index('/* Contextual Sturdy',a);f=s[a:b].replace('SG318SingleScope','SG322SandScope').replace('SG318EmergencyReserve','SG322SandReserve')
def rep(x,y):
 global f
 assert f.count(x)==1,x;f=f.replace(x,y)
rep('SG322SandScope(enum BattlerId foe)','SG322SandScope(enum BattlerId foe,enum BattlerId actor)')
rep('|| gBattleWeather || gFieldStatuses','|| gBattleWeather!=B_WEATHER_SANDSTORM || gFieldStatuses')
rep('|| !SG318Known(b)','|| !SG322SandKnown(b,actor)')
rep('if (gBattleMons[b].hp!=SGTacticalFocusHP(b) || SGTacticalScreenBreaker(b))','if (IS_BATTLER_OF_TYPE(b,TYPE_ROCK) || gBattleMons[b].hp!=SGTacticalFocusHP(b) || SGTacticalScreenBreaker(b))')
rep('|| !SG322SandScope(foe) || !own','|| !SG322SandScope(foe,actor) || !SGTacticalTrait(foe,ABILITY_TINTED_LENS) || SGTacticalTrait(actor,ABILITY_ICE_SCALES) || SGTacticalTrait(actor,ABILITY_THICK_FAT) || !own')
rep('|| SGTacticalTrait(f,ABILITY_TINTED_LENS) || SGTacticalTrait(f,ABILITY_ADAPTABILITY)','|| SGTacticalTrait(f,ABILITY_ADAPTABILITY)')
rep('if (!SG132AdditionalBlock(actor,m) && low>=own) lethal=1;', 'if (SGTacticalTypeModifier(GetMoveType(m),ht)>=UQ_4_12(2.0) && !SG132AdditionalBlock(actor,m) && low>=own) lethal=1;')
rep('if (!SG273AttackRange(b,f,m,&lo,&hi) || !SG287ContactSafe(b,f,m)) return PARTY_SIZE;', '''if (!IsBattleMoveSpecial(m) || MoveMakesContact(m) || IsSlicingMove(m)) return PARTY_SIZE;
                if (!SG273AttackRange(b,f,m,&lo,&hi) || !SG287ContactSafe(b,f,m))
                {
                    /* Do not credit a slow outgoing move's possible SpDef
                     * drop. It is not a timely direct alternative, even in
                     * current sand (expiry can only slow this actor). */
                    if (b!=actor || !SG253Attack(b,f,m) || !IsBattleMoveSpecial(m)
                        || GetMoveAdditionalEffectCount(m)!=1) return PARTY_SIZE;
                    const struct AdditionalEffect *e=GetMoveAdditionalEffectById(m,0);
                    if (e->self || e->preAttackEffect || e->onChargeTurnOnly || e->onlyIfTargetRaisedStats
                        || e->moveEffect!=MOVE_EFFECT_SP_DEF_MINUS_1) return PARTY_SIZE;
                    for (u32 j2=0;j2<MAX_MON_MOVES;j2++) if (SGTacticalEnemyMoveAvailable(f,j2))
                        if (SGTacticalRecoveryEarly(f,b,gBattleMons[f].moves[j2],m)) return PARTY_SIZE;
                    modeled=TRUE;continue;
                }''')
rep('|| 2*allyNormal>=gBattleMons[ally].hp\n        || 2*allyCrit>=gBattleMons[ally].hp)', '''|| 2*(allyNormal+SG322SandTick(gBattleMons[ally].maxHP))>=gBattleMons[ally].hp
        || 2*(allyCrit+SG322SandTick(gBattleMons[ally].maxHP))>=gBattleMons[ally].hp)''')
rep('if (!allowed || 2*cost>=hp) continue;', 'cost+=SG322SandTick(GetMonData(mon,MON_DATA_MAX_HP));\n        if (!allowed || 2*cost>=hp) continue;')
# Exclude any Rock-type live ally or reserve to avoid weather-dependent defense/expiry model, even though conservative special upper ignores defense bonus.
rep('if (!SGDoubleGimmickAllowed(b) || SG140OrderUncertain(b)', 'if (IS_BATTLER_OF_TYPE(b,TYPE_ROCK) || SGTacticalTrait(b,ABILITY_SAND_VEIL) || !SGDoubleGimmickAllowed(b) || SG140OrderUncertain(b)')
rep('enum Type types[3]={GetSpeciesType(sp,0),GetSpeciesType(sp,1),TYPE_MYSTERY};','enum Type types[3]={GetSpeciesType(sp,0),GetSpeciesType(sp,1),TYPE_MYSTERY};\n        if (SGTacticalType(types,TYPE_ROCK) || MonHasTrait(mon,ABILITY_SAND_VEIL)) continue;')
# Keep explicit single-target native pressure bound; Tinted Lens in SG276Pressure.
header='''/* Patch322 independent sand-aware late emergency withdrawal.
 * Sand Stream on the outgoing actor has already established sand; no new
 * weather is predicted. Charge ceil(maxHP/16) to both remaining party
 * members every round even if immune or weather expires. No future foe
 * sand damage credit, no Rock SpDef bonus or weather-dependent attacks.
 * Native Tinted Lens doubling of resisted damage is charged by the
 * existing active and reserve pressure models. All old selectors first. */
static u32 SG322SandTick(u32 hp) { return max(1,(hp+15)/16); }
static bool32 SG322SandTrait(enum BattlerId b,enum BattlerId actor,enum Ability a)
{
    return SG318Trait(b,a) || (b==actor && (a==ABILITY_SAND_RUSH || a==ABILITY_SAND_STREAM
        || a==ABILITY_TOUGH_CLAWS || a==ABILITY_SHARPNESS));
}
static bool32 SG322SandKnown(enum BattlerId b,enum BattlerId actor)
{
    if (!SG322SandTrait(b,actor,gBattleMons[b].ability)) return FALSE;
    for (u32 i=0;i<ARRAY_COUNT(gBattleMons[b].innates);i++)
        if (!SG322SandTrait(b,actor,gBattleMons[b].innates[i])
            || (gBattleMons[b].innates[i]!=ABILITY_NONE && !SG143Trait(b,gBattleMons[b].innates[i]))) return FALSE;
    return TRUE;
}
'''
s=s[:b]+header+f+s[b:]
old='slot=SG320OpeningReserve(b);return slot<PARTY_SIZE?slot:SG321ThickFatReserve(b);';assert s.count(old)==1
s=s.replace(old,'slot=SG320OpeningReserve(b);if (slot<PARTY_SIZE) return slot;\n    slot=SG321ThickFatReserve(b);return slot<PARTY_SIZE?slot:SG322SandReserve(b);');o.write_text(s)
