"""Protect a slower ally with a safe entry and a guaranteed preemptive finish."""
import hashlib
import sys
from pathlib import Path
parent, output = map(Path, sys.argv[1:])
assert hashlib.sha256(parent.read_bytes()).hexdigest() == '07ed7a204673d85fda59b28f230a03cdcb0bbf50e3eb50f9410cf9d395f3253b'
source = parent.read_text()
start = source.index('static bool32 SG331ScopeMode(')
end = source.index('static bool32 SG331Scope(', start)
scope = source[start:end]
scope = scope.replace('    bool32 loneAlly=scopeMode==12;', '''
    bool32 fastCover=scopeMode==13;
    bool32 loneAlly=scopeMode==12;''')
scope = scope.replace('scopeMode!=11 &&', 'scopeMode!=11 && !fastCover &&')
for expr in ['gBattleMons[b].ability','gBattleMons[b].innates[j]']:
    key = f'!SG331Quiet(b,h,{expr})'
    assert scope.count(key) == 1
    scope = scope.replace(key, key + f' && !(fastCover && SG352Quiet(b,h,{expr}))')
helper = '''/* Only plain special threats and no held items or weather. Tinted
 * Lens is budgeted explicitly. There is no enemy reserve to regenerate. */
static bool32 SG352Quiet(enum BattlerId battler, enum BattlerId actor, enum Ability trait)
{
    if (SG346Quiet(trait)) return TRUE;
    if (battler & 1)
        return trait==ABILITY_REGENERATOR || trait==ABILITY_TINTED_LENS || trait==ABILITY_WONDER_SKIN;
    return battler==actor && (trait==ABILITY_CUTE_CHARM || trait==ABILITY_FORCE_RETURN || trait==ABILITY_LIMBER);
}

'''
source = source[:start] + helper + scope + source[end:]
start = source.index('static u32 SG276Reserve(')
code = '''/* This calculation deliberately ignores reductions such as Sturdy.
 * Add Tinted Lens before applying the incoming damage ceiling. */
static u32 SG352RockBound(enum BattlerId foe, enum Move move, u32 defense,
                          const enum Type types[3])
{
    u32 attack=SGTacticalEnemyAttack(foe,FALSE,SGTacticalStat(foe,STAT_SPATK));
    u32 power=SGTacticalEnemyPower(foe,move,TYPE_ROCK,GetMovePower(move));
    if (!attack || !power || !defense) return 65535;
    u32 damage=CalculateBaseDamage(power,attack,gBattleMons[foe].level,defense);
    if (damage>=65535) return 65535;
    damage=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*damage+1)/2:2*damage;
    enum Type foeTypes[3];
    GetBattlerTypes(foe,FALSE,foeTypes);
    if (SGTacticalType(foeTypes,TYPE_ROCK)) damage=(3*damage+1)/2;
    u32 modifier=SGTacticalTypeModifier(TYPE_ROCK,types);
    if (modifier<4096 && SGTacticalTrait(foe,ABILITY_TINTED_LENS)) modifier*=2;
    return (damage*modifier+4095)/4096+4;
}

static u32 SG352FastCover(enum BattlerId actor)
{
    enum BattlerId ally=actor^2;
    u32 live=SGDoubleLiveMask();
    if (!gBattleTurnCounter || (live!=7 && live!=13) || gAbsentBattlerFlags!=(15^live)
        || CountUsablePartyMons(0)!=1 || gBattleMons[actor].hp>=gBattleMons[actor].maxHP
        || !CanBattlerEscape(actor) || !SG331ScopeMode(actor,13) || !SG331EnemyScope()
        || gChosenActionByBattler[ally]==B_ACTION_SWITCH) return PARTY_SIZE;
    enum BattlerId foe=live==7?1:3;
    const struct SGDoubleReceipt *receipt=SGDoubleReceiptFor(actor), *allyReceipt=SGDoubleReceiptFor(ally);
    if (!receipt || !allyReceipt || !SGDoubleSameContext(actor,receipt)
        || (receipt->phase!=SG_RECEIPT_FIGHT && receipt->phase!=SG_RECEIPT_SWITCH)) return PARTY_SIZE;
    struct SGTacticalPlan allyPlan;
    bool32 allyChosen=allyReceipt->phase==SG_RECEIPT_MANUAL;
    if (allyChosen && (!SGDoubleTacticalPlan(actor,receipt,&allyPlan) || allyPlan.target!=foe))
        return PARTY_SIZE;

    for (u32 battler=0;battler<4;battler++) if (IsBattlerAlive(battler)) {
        if (!SG352Quiet(battler,actor,gBattleMons[battler].ability)) return PARTY_SIZE;
        for (u32 i=0;i<ARRAY_COUNT(gBattleMons[battler].innates);i++)
            if (!SG352Quiet(battler,actor,gBattleMons[battler].innates[i])) return PARTY_SIZE;
    }
    enum Move oldAttack=MOVE_NONE, support=MOVE_NONE, threat=MOVE_NONE;
    for (u32 i=0;i<MAX_MON_MOVES;i++) {
        if (SGTacticalMovePPAvailable(actor,i)) {
            enum Move move=gBattleMons[actor].moves[i];
            if (oldAttack || !SG331PlainSpread(actor,move) || !SG253Legal(actor,move))
                return PARTY_SIZE;
            oldAttack=move;
        }
        if (SGTacticalMovePPAvailable(ally,i)) {
            enum Move move=gBattleMons[ally].moves[i];
            u32 low, high;
            if (support || !SG342Plain(ally,move,FALSE,FALSE,TRUE) || (IsSlicingMove(move) && SGTacticalTrait(ally,ABILITY_SHARPNESS))
                || !SG273AttackRangeMode(ally,foe,move,&low,&high,TRUE)) return PARTY_SIZE;
            support=move;
        }
        if (SGTacticalEnemyMoveAvailable(foe,i)) {
            enum Move move=gBattleMons[foe].moves[i];
            if (threat || !SG326Plain(foe,move,FALSE) || GetMoveType(move)!=TYPE_ROCK
                || IsWindMove(move) || IsSlicingMove(move) || GetMoveAccuracy(move)!=100
                || SGTacticalMovePower(foe,actor,move)!=GetMovePower(move)
                || SGTacticalMovePower(foe,ally,move)!=GetMovePower(move)
                || SGTacticalEnemyPower(foe,move,TYPE_ROCK,GetMovePower(move))!=GetMovePower(move))
                return PARTY_SIZE;
            threat=move;
        }
    }
    if (!oldAttack || !support || !threat || (allyChosen && allyPlan.move!=support)
        || gLastMoves[actor]!=oldAttack || gLastResultingMoves[actor]!=oldAttack
        || SGTacticalEffectiveSpeed(actor)>=SGTacticalEffectiveSpeed(foe)) return PARTY_SIZE;
    /* The outgoing ally would take the hit before it can attack.
     * Both continuing allies must survive that full critical separately. */
    enum Type actorTypes[3], allyTypes[3], foeTypes[3];
    GetBattlerTypes(actor,FALSE,actorTypes);
    GetBattlerTypes(ally,FALSE,allyTypes);
    GetBattlerTypes(foe,FALSE,foeTypes);
    u32 pressure=SG143DamageRollsMode(foe,actor,threat,foeTypes,actorTypes,GetMovePower(threat),0,NULL,FALSE,FALSE).high;
    u32 allyCost=max(SG352RockBound(foe,threat,SGTacticalStat(ally,STAT_SPDEF),allyTypes),
                   SG143DamageRollsMode(foe,ally,threat,foeTypes,allyTypes,GetMovePower(threat),0,NULL,TRUE,FALSE).high+4);
    if (pressure<gBattleMons[actor].hp || allyCost>=gBattleMons[ally].hp) return PARTY_SIZE;

    for (u32 slot=0;slot<PARTY_SIZE;slot++) {
        if (slot==gBattlerPartyIndexes[actor] || slot==gBattlerPartyIndexes[ally]) continue;
        struct Pokemon *reserve=&gPlayerParty[slot];
        u32 species=GetMonData(reserve,MON_DATA_SPECIES);
        u32 hp=GetMonData(reserve,MON_DATA_HP), level=GetMonData(reserve,MON_DATA_LEVEL);
        if (!species || species>=NUM_SPECIES || !hp || GetMonData(reserve,MON_DATA_IS_EGG)
            || hp!=GetMonData(reserve,MON_DATA_MAX_HP) || GetMonData(reserve,MON_DATA_STATUS)
            || GetMonData(reserve,MON_DATA_HELD_ITEM) || GetMonData(reserve,MON_DATA_HELD_ITEM_TWO)
            || !SG346Quiet(GetMonAbility(reserve))
            || GetMonData(reserve,MON_DATA_SPEED)<=SGTacticalEffectiveSpeed(foe)
            || GetMonData(reserve,MON_DATA_SPEED)<=SGTacticalEffectiveSpeed(ally)) continue;
        for (u32 i=1;i<=MAX_MON_INNATES;i++) if (IsInnateUnlockedByLevel(i,level)) {
            enum Ability trait=GetSpeciesInnate(species,i);
            if (!SG346Quiet(trait) && trait!=ABILITY_DRAGON_SOUL && trait!=ABILITY_STAKEOUT
                && trait!=ABILITY_EFFECT_SPORE) return PARTY_SIZE;
        }
        enum Type types[3]={GetSpeciesType(species,0),GetSpeciesType(species,1),TYPE_MYSTERY};
        u32 entry=0;
        if (!SG135EntryCost(reserve,types,&entry) || entry
            || SG352RockBound(foe,threat,GetMonData(reserve,MON_DATA_SPDEF),types)>=hp)
            continue;
        enum Move finish=MOVE_NONE;
        for (u32 i=0;i<MAX_MON_MOVES;i++) if (GetMonData(reserve,MON_DATA_PP1+i)) {
            enum Move move=GetMonData(reserve,MON_DATA_MOVE1+i);
            /* An ordinary direct Grass hit. Secondary effects receive no
             * credit because direct damage alone must end the fight. */
            if (finish || !SG129Plain(move) || !IsBattleMoveSpecial(move) || GetMoveType(move)!=TYPE_GRASS
                || GetMovePriority(move) || MoveMakesContact(move) || IsWindMove(move) || IsSlicingMove(move)
                || IsSoundMove(move) || MoveIgnoresTargetAbility(move) || IsZMove(move) || IsMaxMove(move)
                || (GetMoveAccuracy(move) && GetMoveAccuracy(move)!=100)
                || !SG133StableReserveType(reserve,move)) return PARTY_SIZE;
            for (u32 j=0;j<GetMoveAdditionalEffectCount(move);j++) {
                const struct AdditionalEffect *effect=GetMoveAdditionalEffectById(move,j);
                if (effect->moveEffect!=MOVE_EFFECT_SP_DEF_MINUS_1 || effect->preAttackEffect)
                    return PARTY_SIZE;
            }
            finish=move;
        }
        /* No credit for partner damage or Force Return on entry. */
        if (finish && SG320ReserveHit(reserve,types,foe,finish)>=gBattleMons[foe].hp+2)
            return slot;
    }
    return PARTY_SIZE;
}

'''
source = source[:start] + code + source[start:]
key = 'slot=SG325DarkReserve(b);return slot<PARTY_SIZE?slot:SG346Cover(b);'
assert source.count(key) == 1
output.write_text(source.replace(key, '''slot=SG325DarkReserve(b);if (slot<PARTY_SIZE) return slot;
    slot=SG346Cover(b);return slot<PARTY_SIZE?slot:SG352FastCover(b);'''))
