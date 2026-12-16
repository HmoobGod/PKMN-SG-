from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]); raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='833450617b578498f15a1fde8411974dc9933f776cda78cbc05f3f06c481e32d';assert not o.exists();s=raw.decode()
start=s.index('static bool32 SG320BurnScope(void)');end=s.index('static u32 SG320ReserveHit',start)
scope=s[start:end].replace('SG320BurnScope','SG323PhysicalScope').replace('SG320Known','SG323Known').replace('SG320BurnEffect(m)','SG323FreezeEffect(m)').replace('|| GetMoveStrikeCount(m)>1','|| !IsBattleMovePhysical(m) || !MoveMakesContact(m) || GetMoveStrikeCount(m)>1').replace('|| (GetMoveType(m)==TYPE_ROCK && SGTacticalTrait(b,ABILITY_ROCKY_PAYLOAD))','|| IsSoundMove(m) || MoveIgnoresTypeIfFlyingAndUngrounded(m)')
header=r'''/* Independent physical Ice rescue: exact quiet traits, freeze/frostbite
 * immunity through native Ice typing, two whole rounds of critical pressure.
 * No hidden reserve, favorable targeting, enemy chip or entry action credit. */
static bool32 SG323Trait(enum Ability a)
{
    switch (a) {
    case ABILITY_NONE: case ABILITY_SAND_VEIL: case ABILITY_SNOW_CLOAK:
    case ABILITY_STRONG_JAW: case ABILITY_INNER_FOCUS: case ABILITY_TOUGH_CLAWS:
    case ABILITY_THICK_FAT: case ABILITY_ICE_SCALES: case ABILITY_SLUSH_RUSH:
    case ABILITY_WATER_VEIL: case ABILITY_SOUNDPROOF: case ABILITY_UNSTOPPABLE:
    case ABILITY_KEEN_EYE: return TRUE;
    default: return FALSE;
    }
}
static bool32 SG323Known(enum BattlerId b)
{
    if (!SG323Trait(gBattleMons[b].ability)) return FALSE;
    for (u32 i=0;i<ARRAY_COUNT(gBattleMons[b].innates);i++)
        if (!SG323Trait(gBattleMons[b].innates[i])
            || (gBattleMons[b].innates[i]!=ABILITY_NONE && !SG143Trait(b,gBattleMons[b].innates[i]))) return FALSE;
    return TRUE;
}
static bool32 SG323FreezeEffect(enum Move m)
{
    return !GetMoveAdditionalEffectCount(m) || (GetMoveType(m)==TYPE_ICE && SG247FinishEffect(m));
}
'''
body=r'''
static u32 SG323CriticalPressure(enum BattlerId f,const enum Type types[3],u32 def,bool32 fat)
{
    enum Type ft[3];GetBattlerTypes(f,FALSE,ft);
    u32 peak=0;
    for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j))
    {
        enum Move m=gBattleMons[f].moves[j];enum Type t=GetMoveType(m);
        u32 atk=SGTacticalEnemyAttack(f,TRUE,SGTacticalStat(f,STAT_ATK));
        u32 pw=SGTacticalEnemyPower(f,m,t,GetMovePower(m));
        if (!atk || !pw || !def) return 65535;
        uq4_12_t mod=SGTacticalTypeModifier(t,types);
        if (mod>UQ_4_12(1.0)) return 65535;
        if (fat && (t==TYPE_ICE || t==TYPE_FIRE)) atk=(atk+1)/2;
        u32 d=CalculateBaseDamage(pw,atk,gBattleMons[f].level,def);
        /* Each step rounds upward. Extra slack covers native fixed point
         * rounding and base power/attack modifier rounding. No favorable rolls. */
        d=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*d+1)/2:2*d;
        if (SGTacticalType(ft,t)) d=(3*d+1)/2;
        d=(d*(u32)mod+4095)/4096+4;
        peak=max(peak,d);
    }
    return peak;
}
/* Necessary move-family admission only: same active-opponent metadata
 * already used by PhysicalScope, no opponent reserve or chosen action.
 * A clean opening must contain a usable physical Ice secondary-effect
 * attack and cannot contain a usable nonphysical attack.  Reject before
 * receipt planning or expensive forecasts. */
static bool32 SG323PhysicalFamily(void)
{
    if (gBattleTurnCounter || SGDoubleLiveMask()!=15 || gBattlersCount!=4 || gAbsentBattlerFlags) return FALSE;
    bool32 ice=FALSE;
    for (u32 f=1;f<4;f+=2)
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j))
        {
            enum Move m=gBattleMons[f].moves[j];
            if (!IsBattleMovePhysical(m)) return FALSE;
            if (GetMoveType(m)==TYPE_ICE && GetMoveAdditionalEffectCount(m)) ice=TRUE;
        }
    return ice;
}
static u32 SG323OpeningReserve(enum BattlerId actor)
{
    if (!SG323PhysicalFamily()) return PARTY_SIZE;
    enum BattlerId ally=actor^2;
    const struct SGDoubleReceipt *r=SGDoubleReceiptFor(actor),*ar=SGDoubleReceiptFor(ally);
    struct SGTacticalPlan prior;
    u32 own=gBattleMons[actor].hp;
    if (gBattleTurnCounter || !r || !ar || !SGDoubleSameContext(actor,r)
        || (r->phase!=SG_RECEIPT_FIGHT && r->phase!=SG_RECEIPT_SWITCH)
        || (ar->phase==SG_RECEIPT_MANUAL && !SGDoubleTacticalPlan(actor,r,&prior))
        || gChosenActionByBattler[ally]==B_ACTION_SWITCH || !CountUsablePartyMons(0)
        || !CanBattlerEscape(actor) || (B_FLAG_INVERSE_BATTLE && FlagGet(B_FLAG_INVERSE_BATTLE))
        || !SG323PhysicalScope() || !own || own!=gBattleMons[actor].maxHP
        || gBattleMons[ally].hp!=gBattleMons[ally].maxHP || SG274SplitDirect(actor)) return PARTY_SIZE;
    enum Type at[3],ht[3];GetBattlerTypes(ally,FALSE,at);GetBattlerTypes(actor,FALSE,ht);
    if (!SGTacticalType(at,TYPE_ICE) || !SGTacticalTrait(ally,ABILITY_THICK_FAT)
        || SGTacticalType(ht,TYPE_ICE) || SGTacticalTrait(actor,ABILITY_THICK_FAT)) return PARTY_SIZE;
    u32 allyCost=0,allyLow[4]={0};bool32 unavoidable=FALSE;
    for (u32 f=1;f<4;f+=2)
    {
        enum Type ft[3];GetBattlerTypes(f,FALSE,ft);
        struct SGTacticalThreat threat=SGTacticalReadThreat(f,actor);if (!threat.known) return PARTY_SIZE;
        /* Reserve lower damage model must not credit unmodeled defensive traits. */
        if (SGTacticalTrait(f,ABILITY_THICK_FAT) || SGTacticalTrait(f,ABILITY_ICE_SCALES)) return PARTY_SIZE;
        bool32 lethal=FALSE;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j))
        {
            enum Move m=gBattleMons[f].moves[j];u32 pw=GetMovePower(m);
            if (!pw || SGTacticalMovePower(f,actor,m)!=pw || SGTacticalMovePower(f,ally,m)!=pw
                || SG143Accuracy(f,actor,m)!=100 || SG143Accuracy(f,ally,m)!=100
                || SGTacticalRedirectRisk(f,actor,m) || SGTacticalRedirectRisk(f,ally,m)) return PARTY_SIZE;
            u32 low=min(SGTacticalDamageRange(f,actor,m,ft,ht).low,SG143DamageRollsMode(f,actor,m,ft,ht,pw,0,NULL,FALSE,FALSE).low);
            if (GetMoveType(m)==TYPE_ICE && GetMoveAdditionalEffectCount(m)
                && SGTacticalTypeModifier(TYPE_ICE,ht)>UQ_4_12(1.0) && low>=own) lethal=TRUE;
        }
        u32 ac=SG323CriticalPressure(f,at,SGTacticalStat(ally,STAT_DEF),TRUE);
        if (ac>=65535) return PARTY_SIZE;allyCost+=ac;
        u32 timely=0;
        for (u32 b=0;b<4;b+=2)
        {
            u32 peak=0;bool32 modeled=FALSE;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(b,j))
            {
                enum Move m=gBattleMons[b].moves[j];u32 lo,hi;
                if (!IsBattleMoveSpecial(m) || IsSoundMove(m) || !SG273AttackRange(b,f,m) || !SG287ContactSafe(b,f,m)) return PARTY_SIZE;
                modeled=TRUE;if (SG274BeforeFoe(b,f,m)) peak=max(peak,hi);
                if (b==ally && gBattleMons[b].pp[j]>=3) allyLow[f]=max(allyLow[f],lo);
            }
            if (!modeled) return PARTY_SIZE;timely+=peak;
        }
        if (lethal && timely<gBattleMons[f].hp) unavoidable=TRUE;
    }
    if (!unavoidable || 2*allyCost>=gBattleMons[ally].hp || !allyLow[1] || !allyLow[3]
        || (allyLow[1]<gBattleMons[1].hp && allyLow[3]<gBattleMons[3].hp)) return PARTY_SIZE;
    u32 best=PARTY_SIZE,bestMargin=0;
    for (u32 slot=0;slot<PARTY_SIZE;slot++)
    {
        if (slot==gBattlerPartyIndexes[0] || slot==gBattlerPartyIndexes[2]) continue;
        struct Pokemon *mon=&gPlayerParty[slot];u32 sp=GetMonData(mon,MON_DATA_SPECIES),hp=GetMonData(mon,MON_DATA_HP);
        if (!sp || sp>=NUM_SPECIES || !hp || GetMonData(mon,MON_DATA_IS_EGG) || GetMonData(mon,MON_DATA_STATUS)
            || GetMonData(mon,MON_DATA_HELD_ITEM) || GetMonData(mon,MON_DATA_HELD_ITEM_TWO)
            || !SG276ReserveKnown(mon,actor) || !SG323Trait(GetMonAbility(mon)) || !MonHasTrait(mon,ABILITY_THICK_FAT)) continue;
        bool32 quiet=TRUE;u32 lv=GetMonData(mon,MON_DATA_LEVEL);
        for (u32 i=1;i<=MAX_MON_INNATES;i++) if (IsInnateUnlockedByLevel(i,lv) && !SG323Trait(GetSpeciesInnate(sp,i))) quiet=FALSE;
        if (!quiet) continue;
        enum Type types[3]={GetSpeciesType(sp,0),GetSpeciesType(sp,1),TYPE_MYSTERY};
        u32 entry=0;if (!SGTacticalType(types,TYPE_ICE) || !SG135EntryCost(mon,types,&entry) || entry) continue;
        u32 cost=0;bool32 allowed=TRUE;
        /* All usable reserve moves must fit the same simple special-attack
         * scope; no promised cleanup from an unmodeled move choice. */
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (GetMonData(mon,MON_DATA_PP1+j))
        {
            enum Move m=GetMonData(mon,MON_DATA_MOVE1+j);
            if (!SG129Plain(m) || !IsBattleMoveSpecial(m) || GetMovePriority(m) || MoveMakesContact(m)
                || GetMoveAdditionalEffectCount(m) || MoveIgnoresTargetAbility(m) || IsSoundMove(m)
                || IsZMove(m) || IsMaxMove(m) || !SG133StableReserveType(mon,m)
                || (GetMoveAccuracy(m) && GetMoveAccuracy(m)!=100)) allowed=FALSE;
        }
        for (u32 f=1;f<4;f+=2)
        {
            u32 pressure=SG323CriticalPressure(f,types,GetMonData(mon,MON_DATA_DEF),TRUE);
            if (pressure>=65535) allowed=FALSE;cost+=pressure;
            u32 hit=0;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (GetMonData(mon,MON_DATA_PP1+j)>=3)
            {
                enum Move m=GetMonData(mon,MON_DATA_MOVE1+j);
                if (SG129Plain(m) && IsBattleMoveSpecial(m) && !GetMovePriority(m) && !MoveMakesContact(m)
                    && !GetMoveAdditionalEffectCount(m) && !MoveIgnoresTargetAbility(m) && !IsSoundMove(m)
                    && !IsZMove(m) && !IsMaxMove(m) && SG133StableReserveType(mon,m)
                    && (!GetMoveAccuracy(m)||GetMoveAccuracy(m)==100)) hit=max(hit,SG320ReserveHit(mon,types,f,m));
            }
            if (!hit || hit+allyLow[f]<gBattleMons[f].hp) allowed=FALSE;
        }
        if (!allowed || 2*cost>=hp) continue;
        u32 margin=min(hp-2*cost,gBattleMons[ally].hp-2*allyCost);
        if (best==PARTY_SIZE || margin>bestMargin) {best=slot;bestMargin=margin;}
    }
    return best;
}
'''.replace('SG273AttackRange(b,f,m)','SG273AttackRange(b,f,m,&lo,&hi)')
anchor='static u32 SG276Reserve(enum BattlerId b)\n{';assert s.count(anchor)==1;s=s.replace(anchor,header+scope+body+'\n'+anchor)
a='slot=SG321ThickFatReserve(b);return slot<PARTY_SIZE?slot:SG322SandReserve(b);';assert s.count(a)==1;s=s.replace(a,'slot=SG321ThickFatReserve(b);if (slot<PARTY_SIZE) return slot;\n    slot=SG322SandReserve(b);return slot<PARTY_SIZE?slot:SG323OpeningReserve(b);');o.write_text(s)
