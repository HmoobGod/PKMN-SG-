from pathlib import Path
import sys,hashlib
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='d19a4e55aada2d1e0c4e0b1d092da517a308cebc2a6f773726f4893c4fc5ceab';assert not o.exists()
# Independent opening burn-aware scope. No changes to accepted scopes.
a=s.index('static bool32 SG273ScopeWithSpeed(');b=s.index('static bool32 SG273ScopeEx(',a);scope=s[a:b]
scope=scope.replace('SG273ScopeWithSpeed(bool32 replacement, u32 observedSlow)','SG319BurnScope(void)').replace('(!replacement && CountUsablePartyMons(1))','CountUsablePartyMons(1)').replace('!(observedSlow==3 ? SG301ContextKnown(b) : SG247Known(b))','!SG319Known(b)')
scope=scope.replace('if (gBattleMons[b].statStages[j]!=DEFAULT_STAT_STAGE\n                && !((b&1) && gBattleMons[b].statStages[j]<DEFAULT_STAT_STAGE && ((observedSlow==TRUE && j==STAT_SPEED) || ((observedSlow==2 || observedSlow==3) && (j==STAT_ATK || j==STAT_SPATK))))) return FALSE;','if (gBattleMons[b].statStages[j]!=DEFAULT_STAT_STAGE) return FALSE;')
scope=scope.replace('GetMoveStrikeCount(m)>1 || GetMoveAdditionalEffectCount(m) || MoveIgnoresTargetAbility(m)','GetMoveStrikeCount(m)>1 || !SG319BurnEffect(m) || MoveIgnoresTargetAbility(m)')
assert 'observedSlow' not in scope and 'replacement' not in scope
known='''/* Contextual Sturdy is permitted only on a revealed foe, with all
 * damage credit capped at HP-1 while its full-HP trigger can apply.
 * Exactly ordinary single-target special hits, optionally target burn. */
static bool32 SG319Trait(enum BattlerId b,enum Ability a)
{
    return SG247KnownTrait(b,a) || ((b&1) && a==ABILITY_STURDY);
}
static bool32 SG319Known(enum BattlerId b)
{
    if (!SG319Trait(b,gBattleMons[b].ability)) return FALSE;
    for (u32 i=0;i<ARRAY_COUNT(gBattleMons[b].innates);i++)
        if (!SG319Trait(b,gBattleMons[b].innates[i])
            || (gBattleMons[b].innates[i]!=ABILITY_NONE && !SG143Trait(b,gBattleMons[b].innates[i]))) return FALSE;
    return TRUE;
}
static bool32 SG319BurnEffect(enum Move m)
{
    u32 n=GetMoveAdditionalEffectCount(m);
    if (!n) return TRUE;
    if (n!=1 || GetMoveType(m)!=TYPE_FIRE || !IsBattleMoveSpecial(m)) return FALSE;
    const struct AdditionalEffect *e=GetMoveAdditionalEffectById(m,0);
    return !e->self && !e->preAttackEffect && !e->onChargeTurnOnly && !e->onlyIfTargetRaisedStats
        && e->moveEffect==MOVE_EFFECT_BURN;
}
static u32 SG319SturdyCap(enum BattlerId f,u32 hit)
{
    if (GetConfig(B_STURDY)>=GEN_5 && SGTacticalTrait(f,ABILITY_STURDY)
        && gBattleMons[f].hp==gBattleMons[f].maxHP)
        return min(hit,gBattleMons[f].hp-1);
    return hit;
}
static u32 SG319BurnTick(u32 maxhp)
{
    return max(1,maxhp/((GetConfig(B_BURN_DAMAGE)>=GEN_7 || GetConfig(B_BURN_DAMAGE)==GEN_1)?16:8));
}
'''
# All native reserve lower-bound checks retained except explicit Sturdy cap.
a=s.index('static u32 SG131ReserveHit(');b=s.index('/* Reserve grounding:',a);hit=s[a:b].replace('SG131ReserveHit(', 'SG319ReserveHit(').replace(' || SGTacticalTrait(foe, ABILITY_STURDY)', '')
hit=hit.replace('return SGTacticalRoll(base, DMG_ROLL_PERCENT_LO,','return SG319SturdyCap(foe,SGTacticalRoll(base, DMG_ROLL_PERCENT_LO,').replace('UQ_4_12(1.0), UQ_4_12(1.0));','UQ_4_12(1.0), UQ_4_12(1.0)));')
new='''/* Full-HP opening rescue for a verified burn-capable special threat.
 * All earlier selectors retain priority. All attacks are ordinary special,
 * so possible burn cannot lower their damage. Charge full native burn
 * residual every budgeted round, even when Water Veil would prevent it.
 * With no independent ACTIVE ALLY solo answer, charge THREE rounds instead of
 * two: the entry turn spends one action, each foe has a combined answer.
 * No future selected targets, chip, order, crit or residual credit. */
static u32 SG319OpeningReserve(enum BattlerId actor)
{
    enum BattlerId ally=actor^2;
    const struct SGDoubleReceipt *r=SGDoubleReceiptFor(actor),*ar=SGDoubleReceiptFor(ally);
    struct SGTacticalPlan prior;
    u32 own=gBattleMons[actor].hp;
    if (gBattleTurnCounter || !r || !ar || !SGDoubleSameContext(actor,r)
        || (r->phase!=SG_RECEIPT_FIGHT && r->phase!=SG_RECEIPT_SWITCH)
        || (ar->phase==SG_RECEIPT_MANUAL && !SGDoubleTacticalPlan(actor,r,&prior))
        || gChosenActionByBattler[ally]==B_ACTION_SWITCH || !CountUsablePartyMons(0)
        || !CanBattlerEscape(actor) || (B_FLAG_INVERSE_BATTLE && FlagGet(B_FLAG_INVERSE_BATTLE))
        || !SG319BurnScope() || !own || own!=gBattleMons[actor].maxHP
        || gBattleMons[ally].hp!=gBattleMons[ally].maxHP
        || SGTacticalTrait(actor,ABILITY_ICE_SCALES) || SGTacticalTrait(actor,ABILITY_THICK_FAT)
        || SG274SplitDirect(actor)) return PARTY_SIZE;
    enum Type at[3],ht[3];GetBattlerTypes(ally,FALSE,at);GetBattlerTypes(actor,FALSE,ht);
    u32 allyNormal=0,allyCrit=0,unmitigated=0,unavoidable=0,allyLow[4]={0};
    bool32 burnThreat=FALSE;
    for (u32 f=1;f<4;f+=2)
    {
        enum Type ft[3];GetBattlerTypes(f,FALSE,ft);
        struct SGTacticalThreat t=SGTacticalReadThreat(f,ally);if (!t.known) return PARTY_SIZE;
        if (SGTacticalTrait(f,ABILITY_SHADOW_TAG) || SGTacticalTrait(f,ABILITY_ARENA_TRAP)
            || SGTacticalTrait(f,ABILITY_MAGNET_PULL) || SGTacticalTrait(f,ABILITY_PRESSURE)
            || SGTacticalTrait(f,ABILITY_STAKEOUT) || SGTacticalTrait(f,ABILITY_MOLD_BREAKER)
            || SGTacticalTrait(f,ABILITY_TERAVOLT) || SGTacticalTrait(f,ABILITY_TURBOBLAZE)
            || SGTacticalTrait(f,ABILITY_TINTED_LENS) || SGTacticalTrait(f,ABILITY_ADAPTABILITY)
            || SGTacticalTrait(f,ABILITY_ELECTROMORPHOSIS) || SGTacticalTrait(f,ABILITY_SHEER_FORCE)) return PARTY_SIZE;
        u32 lethal=0,normal=0,critical=0;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j))
        {
            enum Move m=gBattleMons[f].moves[j];u32 pw=GetMovePower(m);
            if (!pw || !IsBattleMoveSpecial(m) || MoveMakesContact(m) || IsSoundMove(m)
                || MoveIgnoresTypeIfFlyingAndUngrounded(m) || MoveIgnoresTargetAbility(m)
                || SGTacticalMovePower(f,actor,m)!=pw || SGTacticalMovePower(f,ally,m)!=pw
                || SG143Accuracy(f,actor,m)!=100 || SG143Accuracy(f,ally,m)!=100
                || SGTacticalRedirectRisk(f,actor,m) || SGTacticalRedirectRisk(f,ally,m)) return PARTY_SIZE;
            u32 low=min(SGTacticalDamageRange(f,actor,m,ft,ht).low,SG143DamageRollsMode(f,actor,m,ft,ht,pw,0,NULL,FALSE,FALSE).low);
            if (GetMoveAdditionalEffectCount(m) && !SG132AdditionalBlock(actor,m) && low>=own) lethal=1;
            if (GetMoveAdditionalEffectCount(m)) burnThreat=TRUE;
            u32 hi=max(t.special,SG143DamageRollsMode(f,ally,m,ft,at,pw,0,NULL,FALSE,FALSE).high);
            u32 ch=max(SG143DamageRollsMode(f,ally,m,ft,at,pw,0,NULL,TRUE,FALSE).high,
                hi?uq4_12_multiply_by_int_half_down(GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?UQ_4_12(1.5):UQ_4_12(2.0),hi)+1:0);
            /* Thick Fat halves the native attack modifier for Fire/Ice.
             * Only nonweak typing, exact clean live trait and no bypass.
             * Extra four HP covers base +2 and fixed-point rounding;
             * no reserve Thick Fat or burn-immunity reduction credited. */
            if ((GetMoveType(m)==TYPE_FIRE || GetMoveType(m)==TYPE_ICE)
                && SGTacticalTrait(ally,ABILITY_THICK_FAT)
                && SGTacticalTypeModifier(GetMoveType(m),at)<=UQ_4_12(1.0))
            { hi=(hi+1)/2+4;ch=(ch+1)/2+4; }
            normal=max(normal,hi);critical=max(critical,ch);
        }
        unmitigated+=t.special;allyNormal+=normal;allyCrit+=critical;
        u32 timely=0;
        for (u32 b=0;b<4;b+=2)
        {
            u32 peak=0;bool32 modeled=FALSE;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(b,j))
            {
                enum Move m=gBattleMons[b].moves[j];u32 lo,hi;
                if (!IsBattleMoveSpecial(m) || !SG273AttackRange(b,f,m,&lo,&hi) || !SG287ContactSafe(b,f,m)) return PARTY_SIZE;
                modeled=TRUE;
                if (SG274BeforeFoe(b,f,m)) peak=max(peak,hi);
                if (b==ally && gBattleMons[b].pp[j]>=3) allyLow[f]=max(allyLow[f],SG319SturdyCap(f,lo));
            }
            if (!modeled) return PARTY_SIZE;
            timely+=peak;
        }
        if (lethal && timely<gBattleMons[f].hp) unavoidable|=1u<<f;
    }
    if (!burnThreat || !unavoidable || !allyLow[1] || !allyLow[3]
        || SGTacticalPressure(ally,at)>unmitigated) return PARTY_SIZE;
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
            && !SG308QuietResistTrait(GetSpeciesInnate(sp,i)) && GetSpeciesInnate(sp,i)!=ABILITY_WATER_VEIL) quiet=FALSE;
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
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (GetMonData(mon,MON_DATA_PP1+j)>=3)
            {
                enum Move m=GetMonData(mon,MON_DATA_MOVE1+j);
                if (SG129Plain(m) && IsBattleMoveSpecial(m) && !GetMovePriority(m) && !MoveMakesContact(m) && !GetMoveAdditionalEffectCount(m)
                    && !MoveIgnoresTargetAbility(m) && !IsSoundMove(m) && !IsZMove(m) && !IsMaxMove(m)
                    && SG133StableReserveType(mon,m) && (!GetMoveAccuracy(m)||GetMoveAccuracy(m)==100))
                    hit=max(hit,SG319ReserveHit(mon,types,f,m));
            }
            if (!hit || hit+allyLow[f]<gBattleMons[f].hp) allowed=FALSE;
            /* The reserve cannot act during its entry turn. Only an independent
             * ally solo answer makes a two-round cleanup feasible. */
            if (allyLow[f]>=gBattleMons[f].hp) solo|=1u<<f;
        }
        u32 rounds=solo?2:3;
        /* Both independent budgets assume all revealed enemy hits are
         * critical and each end-turn burn tick occurs. No probability cap. */
        cost+=SG319BurnTick(GetMonData(mon,MON_DATA_MAX_HP));
        u32 ac=max(allyNormal,allyCrit)+SG319BurnTick(gBattleMons[ally].maxHP);
        if (!allowed || rounds*cost>=hp || rounds*ac>=gBattleMons[ally].hp) continue;
        u32 margin=min(hp-rounds*cost,gBattleMons[ally].hp-rounds*ac);
        if (best==PARTY_SIZE || margin>bestMargin) {best=slot;bestMargin=margin;}
    }
    return best;
}

'''
a=s.index('static u32 SG276Reserve(enum BattlerId b)');s=s[:a]+known+scope+hit+new+s[a:]
old='slot=SG317EmergencyReserve(b);return slot<PARTY_SIZE?slot:SG318EmergencyReserve(b);';assert s.count(old)==1;s=s.replace(old,'''slot=SG317EmergencyReserve(b);if (slot<PARTY_SIZE) return slot;
    slot=SG318EmergencyReserve(b);return slot<PARTY_SIZE?slot:SG319OpeningReserve(b);''');o.write_text(s)
