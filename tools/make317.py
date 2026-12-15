from pathlib import Path
import sys,hashlib
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='228edef54f6a64c11a3e1d3464b93ac66518fc4f24cbb1c14330e3c6342d9242';assert not o.exists()
a=s.index('static u32 SG276Reserve(enum BattlerId b)')
new='''/* Patch317 experiment: late emergency withdrawal from an unavoidable
 * lethal ordinary special hit. No presumed partner KO, entry heal or
 * enemy target credit. Both remaining teammates budget two rounds;
 * retain the existing conservative critical union bound and Ice Scales
 * reserve projection. Each revealed foe has a full-current-HP combined
 * answer, at least one a solo answer. Never read opposing reserves. */
static u32 SG317EmergencyReserve(enum BattlerId actor)
{
    enum BattlerId ally=actor^2;
    const struct SGDoubleReceipt *r=SGDoubleReceiptFor(actor),*ar=SGDoubleReceiptFor(ally);
    struct SGTacticalPlan prior;
    u32 own=gBattleMons[actor].hp;
    if (!gBattleTurnCounter || !r || !ar || !SGDoubleSameContext(actor,r)
        || (r->phase!=SG_RECEIPT_FIGHT && r->phase!=SG_RECEIPT_SWITCH)
        || (ar->phase==SG_RECEIPT_MANUAL && !SGDoubleTacticalPlan(actor,r,&prior))
        || gChosenActionByBattler[ally]==B_ACTION_SWITCH || !CountUsablePartyMons(0)
        || !CanBattlerEscape(actor) || (B_FLAG_INVERSE_BATTLE && FlagGet(B_FLAG_INVERSE_BATTLE))
        || !SG273Scope() || !own || own>(gBattleMons[actor].maxHP+7)/8
        || SG274SplitDirect(actor)) return PARTY_SIZE;
    enum Type at[3],ht[3];GetBattlerTypes(ally,FALSE,at);GetBattlerTypes(actor,FALSE,ht);
    u32 allyNormal=0,allyCrit=0,risk=0,unavoidable=0,allyLow[4]={0};
    for (u32 f=1;f<4;f+=2)
    {
        enum Type ft[3];GetBattlerTypes(f,FALSE,ft);
        struct SGTacticalThreat t=SGTacticalReadThreat(f,ally);if (!t.known) return PARTY_SIZE;
        if (SGTacticalTrait(f,ABILITY_SHADOW_TAG) || SGTacticalTrait(f,ABILITY_ARENA_TRAP)
            || SGTacticalTrait(f,ABILITY_MAGNET_PULL) || SGTacticalTrait(f,ABILITY_PRESSURE)
            || SGTacticalTrait(f,ABILITY_STAKEOUT) || SGTacticalTrait(f,ABILITY_MOLD_BREAKER)
            || SGTacticalTrait(f,ABILITY_TERAVOLT) || SGTacticalTrait(f,ABILITY_TURBOBLAZE)
            || SGTacticalTrait(f,ABILITY_TINTED_LENS) || SGTacticalTrait(f,ABILITY_ADAPTABILITY)
            || SGTacticalTrait(f,ABILITY_ELECTROMORPHOSIS)) return PARTY_SIZE;
        u32 lethal=0,normal=0,critical=0,odds=0;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j))
        {
            enum Move m=gBattleMons[f].moves[j];u32 pw=GetMovePower(m);
            if (!pw || !IsBattleMoveSpecial(m) || MoveMakesContact(m) || IsSoundMove(m)
                || MoveIgnoresTypeIfFlyingAndUngrounded(m) || MoveIgnoresTargetAbility(m)
                || SGTacticalMovePower(f,actor,m)!=pw || SGTacticalMovePower(f,ally,m)!=pw
                || SG143Accuracy(f,actor,m)!=100 || SG143Accuracy(f,ally,m)!=100
                || SGTacticalRedirectRisk(f,actor,m) || SGTacticalRedirectRisk(f,ally,m)) return PARTY_SIZE;
            u32 low=min(SGTacticalDamageRange(f,actor,m,ft,ht).low,SG143DamageRollsMode(f,actor,m,ft,ht,pw,0,NULL,FALSE,FALSE).low);
            if (!SG132AdditionalBlock(actor,m) && low>=own) lethal=1;
            u32 hi=max(t.special,SG143DamageRollsMode(f,ally,m,ft,at,pw,0,NULL,FALSE,FALSE).high);
            u32 ch=max(SG143DamageRollsMode(f,ally,m,ft,at,pw,0,NULL,TRUE,FALSE).high,
                hi?uq4_12_multiply_by_int_half_down(GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?UQ_4_12(1.5):UQ_4_12(2.0),hi)+1:0);
            struct SG143Odds o=SG143CritOdds(f,ally,m);
            if (!o.denominator || o.denominator>256 || o.numerator>o.denominator) return PARTY_SIZE;
            normal=max(normal,hi);critical=max(critical,ch);
            if (ch>hi) odds=max(odds,(10000*o.numerator+o.denominator-1)/o.denominator);
        }
        allyNormal+=normal;allyCrit+=critical;risk+=odds;
        u32 timely=0;
        for (u32 b=0;b<4;b+=2)
        {
            u32 peak=0;bool32 modeled=FALSE;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(b,j))
            {
                enum Move m=gBattleMons[b].moves[j];u32 lo,hi;
                if (!SG273AttackRange(b,f,m,&lo,&hi) || !SG287ContactSafe(b,f,m)) return PARTY_SIZE;
                modeled=TRUE;
                if (SG274BeforeFoe(b,f,m)) peak=max(peak,hi);
                if (b==ally && gBattleMons[b].pp[j]>=2) allyLow[f]=max(allyLow[f],lo);
            }
            if (!modeled) return PARTY_SIZE;
            timely+=peak;
        }
        if (lethal && timely<gBattleMons[f].hp) unavoidable|=1u<<f;
    }
    if (!unavoidable || !allyLow[1] || !allyLow[3] || SGTacticalPressure(ally,at)>allyNormal
        || 2*allyNormal>=gBattleMons[ally].hp
        || (2*allyCrit>=gBattleMons[ally].hp && 2*risk>1000)) return PARTY_SIZE;
    u32 best=PARTY_SIZE,bestMargin=0;
    for (u32 slot=0;slot<PARTY_SIZE;slot++)
    {
        if (slot==gBattlerPartyIndexes[0] || slot==gBattlerPartyIndexes[2]) continue;
        struct Pokemon *mon=&gPlayerParty[slot];u32 sp=GetMonData(mon,MON_DATA_SPECIES),hp=GetMonData(mon,MON_DATA_HP);
        if (!sp || sp>=NUM_SPECIES || !hp || hp<GetMonData(mon,MON_DATA_MAX_HP)/5
            || GetMonData(mon,MON_DATA_IS_EGG) || GetMonData(mon,MON_DATA_STATUS)
            || GetMonData(mon,MON_DATA_HELD_ITEM) || GetMonData(mon,MON_DATA_HELD_ITEM_TWO)
            || !SG276ReserveKnown(mon,actor) || !SG308QuietResistTrait(GetMonAbility(mon))
            || !MonHasTrait(mon,ABILITY_ICE_SCALES)) continue;
        bool32 quiet=TRUE;u32 lv=GetMonData(mon,MON_DATA_LEVEL);
        for (u32 i=1;i<=MAX_MON_INNATES;i++) if (IsInnateUnlockedByLevel(i,lv)
            && !SG308QuietResistTrait(GetSpeciesInnate(sp,i))) quiet=FALSE;
        if (!quiet) continue;
        enum Type types[3]={GetSpeciesType(sp,0),GetSpeciesType(sp,1),TYPE_MYSTERY};
        u32 entry=0;if (!SG135EntryCost(mon,types,&entry) || entry) continue;
        u32 cost=0,solo=0;bool32 allowed=TRUE;
        for (u32 f=1;f<4;f+=2)
        {
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j))
                if (SGTacticalTypeModifier(GetMoveType(gBattleMons[f].moves[j]),types)>UQ_4_12(1.0)) allowed=FALSE;
            u32 pressure=SG276Pressure(mon,types,f);
            if (pressure>=65535) allowed=FALSE;
            cost+=(pressure+1)/2+2;
            u32 hit=0;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (GetMonData(mon,MON_DATA_PP1+j)>=2)
            {
                enum Move m=GetMonData(mon,MON_DATA_MOVE1+j);
                if (SG129Plain(m) && !GetMovePriority(m) && !MoveMakesContact(m) && !GetMoveAdditionalEffectCount(m)
                    && !MoveIgnoresTargetAbility(m) && !IsSoundMove(m) && !IsZMove(m) && !IsMaxMove(m)
                    && SG133StableReserveType(mon,m) && (!GetMoveAccuracy(m)||GetMoveAccuracy(m)==100))
                    hit=max(hit,SG131ReserveHit(mon,types,f,m));
            }
            if (!hit || hit+allyLow[f]<gBattleMons[f].hp) allowed=FALSE;
            if (max(hit,allyLow[f])>=gBattleMons[f].hp) solo|=1u<<f;
        }
        if (!allowed || !solo || 2*cost>=hp) continue;
        u32 margin=hp-2*cost;
        if (best==PARTY_SIZE || margin>bestMargin) {best=slot;bestMargin=margin;}
    }
    return best;
}

'''
s=s[:a]+new+s[a:];old='slot=SG308ResistantCompare(b,TRUE);return slot<PARTY_SIZE?slot:SG308ResistantCompare(b,2);';new='''slot=SG308ResistantCompare(b,TRUE);if (slot<PARTY_SIZE) return slot;
    slot=SG308ResistantCompare(b,2);return slot<PARTY_SIZE?slot:SG317EmergencyReserve(b);''';assert s.count(old)==1;s=s.replace(old,new);o.write_text(s)
