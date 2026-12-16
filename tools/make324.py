from pathlib import Path
import sys,hashlib
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='ff9c6bab23b0068d4c51cba74b585814627b1528495f05081ae4d0c4fecc8802';assert not o.exists();s=raw.decode()
# Independent scope; do not change any accepted selector.
start=s.index('static bool32 SG323PhysicalScope(void)');end=s.index('static u32 SG323CriticalPressure',start)
scope=s[start:end].replace('SG323PhysicalScope','SG324GhostScope').replace('SG323Known(b)','SG324Known(b)').replace('SG323FreezeEffect(m)','SG324ImmuneEffect(m)').replace('|| gBattleMons[b].volatiles.gastroAcid','|| gBattleMons[b].volatiles.foresight || gBattleMons[b].volatiles.gastroAcid').replace('if (GetMoveEffect(m)!=EFFECT_HIT','if (gBattleMons[b].pp[j]<4 || !SG324MoveFamily(m) || GetMoveEffect(m)!=EFFECT_HIT')
header=r'''/* Full-immunity opening withdrawal, separate from accepted Ice rescue.
 * No target prediction or favorable critical roll: both continuing allies
 * are immune to every scoped opposing attack. Require a real incoming
 * damage risk and a full-current cleanup path, not an immunity-only stall. */
static bool32 SG324MoveFamily(enum Move m)
{
    enum Type t=GetMoveType(m);
    return IsBattleMovePhysical(m) && (t==TYPE_NORMAL || t==TYPE_FIGHTING);
}
static bool32 SG324Family(void)
{
    if (gBattleTurnCounter || SGDoubleLiveMask()!=15 || gBattlersCount!=4 || gAbsentBattlerFlags) return FALSE;
    for (u32 f=1;f<4;f+=2)
    {
        bool32 known=FALSE;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j))
        {
            if (!SG324MoveFamily(gBattleMons[f].moves[j])) return FALSE;
            known=TRUE;
        }
        if (!known) return FALSE;
    }
    return TRUE;
}
static bool32 SG324Trait(enum Ability a,bool32 owned)
{
    if (SG323Trait(a) || a==ABILITY_QUICK_FEET) return TRUE;
    /* Owned Levitate does not bypass Ghost immunity; Poison Touch cannot
     * trigger on noncontact cleanup, Cursed Body cannot trigger on an
     * immune hit. Neither is credited for damage or disruption. */
    return owned && (a==ABILITY_LEVITATE || a==ABILITY_POISON_TOUCH || a==ABILITY_CURSED_BODY);
}
static bool32 SG324Known(enum BattlerId b)
{
    if (!SG324Trait(gBattleMons[b].ability,!(b&1))) return FALSE;
    for (u32 i=0;i<ARRAY_COUNT(gBattleMons[b].innates);i++)
        if (!SG324Trait(gBattleMons[b].innates[i],!(b&1))
            || (gBattleMons[b].innates[i]!=ABILITY_NONE && !SG143Trait(b,gBattleMons[b].innates[i]))) return FALSE;
    return TRUE;
}
static bool32 SG324ImmuneEffect(enum Move m)
{
    u32 n=GetMoveAdditionalEffectCount(m);
    if (!n) return TRUE;
    if (n!=1) return FALSE;
    const struct AdditionalEffect *e=GetMoveAdditionalEffectById(m,0);
    return !e->self && !e->preAttackEffect && !e->onChargeTurnOnly && !e->onlyIfTargetRaisedStats
        && e->moveEffect==MOVE_EFFECT_PARALYSIS;
}
'''
body=r'''
static u32 SG324GhostReserve(enum BattlerId actor)
{
    if (!SG324Family()) return PARTY_SIZE;
    enum BattlerId ally=actor^2;
    enum Type at[3],ht[3];GetBattlerTypes(ally,FALSE,at);GetBattlerTypes(actor,FALSE,ht);
    if (!SGTacticalType(at,TYPE_GHOST) || SGTacticalType(ht,TYPE_GHOST)) return PARTY_SIZE;
    const struct SGDoubleReceipt *r=SGDoubleReceiptFor(actor),*ar=SGDoubleReceiptFor(ally);
    struct SGTacticalPlan prior;
    u32 own=gBattleMons[actor].hp;
    if (!r || !ar || !SGDoubleSameContext(actor,r)
        || (r->phase!=SG_RECEIPT_FIGHT && r->phase!=SG_RECEIPT_SWITCH)
        || (ar->phase==SG_RECEIPT_MANUAL && !SGDoubleTacticalPlan(actor,r,&prior))
        || gChosenActionByBattler[ally]==B_ACTION_SWITCH || !CountUsablePartyMons(0)
        || !CanBattlerEscape(actor) || (B_FLAG_INVERSE_BATTLE && FlagGet(B_FLAG_INVERSE_BATTLE))
        || !SG324GhostScope() || !own || own!=gBattleMons[actor].maxHP
        || gBattleMons[ally].hp!=gBattleMons[ally].maxHP || SG274SplitDirect(actor)) return PARTY_SIZE;
    u32 allyLow[4]={0}, seriousMask=0, soloMask[4]={0};bool32 unavoidable=FALSE;
    for (u32 f=1;f<4;f+=2)
    {
        enum Type ft[3];GetBattlerTypes(f,FALSE,ft);
        struct SGTacticalThreat threat=SGTacticalReadThreat(f,actor);if (!threat.known) return PARTY_SIZE;
        if (SGTacticalTrait(f,ABILITY_THICK_FAT) || SGTacticalTrait(f,ABILITY_ICE_SCALES)) return PARTY_SIZE;
        bool32 serious=FALSE;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j))
        {
            enum Move m=gBattleMons[f].moves[j];enum Type t=GetMoveType(m);u32 pw=GetMovePower(m);
            if (!pw || SGTacticalTypeModifier(t,at)!=0 || SGTacticalMovePower(f,actor,m)!=pw
                || SG143Accuracy(f,actor,m)!=100 || SGTacticalRedirectRisk(f,actor,m)) return PARTY_SIZE;
            u32 low=min(SGTacticalDamageRange(f,actor,m,ft,ht).low,SG143DamageRollsMode(f,actor,m,ft,ht,pw,0,NULL,FALSE,FALSE).low);
            if (low*3>=own) serious=TRUE;
        }
        u32 timely=0;
        for (u32 b=0;b<4;b+=2)
        {
            u32 peak=0;bool32 modeled=FALSE;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(b,j))
            {
                enum Move m=gBattleMons[b].moves[j];u32 lo,hi;
                if (!IsBattleMoveSpecial(m) || IsSoundMove(m) || !SG273AttackRange(b,f,m,&lo,&hi) || !SG287ContactSafe(b,f,m)) return PARTY_SIZE;
                modeled=TRUE;if (SG274BeforeFoe(b,f,m)) peak=max(peak,hi);
                if (b==ally && gBattleMons[b].pp[j]>=4) allyLow[f]=max(allyLow[f],lo);
            }
            if (!modeled) return PARTY_SIZE;timely+=peak;
            if (peak>=gBattleMons[f].hp) soloMask[f]|=1u<<b;
        }
        if (serious) { seriousMask|=1u<<f; if (timely<gBattleMons[f].hp) unavoidable=TRUE; }
    }
    /* Two simultaneous serious sources cannot both be denied by the
     * same fast attacker. Even optimistic per-actor KO bounds require
     * distinct actors to remove both in one turn. Keep the earlier
     * SG274SplitDirect veto; no speculative enemy targeting credit. */
    bool32 splitPossible=((soloMask[1]&1) && (soloMask[3]&4)) || ((soloMask[1]&4) && (soloMask[3]&1));
    if (seriousMask==0xA && !splitPossible) unavoidable=TRUE;
    if (!unavoidable || !allyLow[1] || !allyLow[3]) return PARTY_SIZE;
    u32 best=PARTY_SIZE,bestMargin=0;
    for (u32 slot=0;slot<PARTY_SIZE;slot++)
    {
        if (slot==gBattlerPartyIndexes[0] || slot==gBattlerPartyIndexes[2]) continue;
        struct Pokemon *mon=&gPlayerParty[slot];u32 sp=GetMonData(mon,MON_DATA_SPECIES),hp=GetMonData(mon,MON_DATA_HP);
        if (!sp || sp>=NUM_SPECIES || !hp || GetMonData(mon,MON_DATA_IS_EGG) || GetMonData(mon,MON_DATA_STATUS)
            || GetMonData(mon,MON_DATA_HELD_ITEM) || GetMonData(mon,MON_DATA_HELD_ITEM_TWO)
            || !SG324Trait(GetMonAbility(mon),TRUE)) continue;
        bool32 quiet=TRUE;u32 lv=GetMonData(mon,MON_DATA_LEVEL);
        for (u32 i=1;i<=MAX_MON_INNATES;i++) if (IsInnateUnlockedByLevel(i,lv) && !SG324Trait(GetSpeciesInnate(sp,i),TRUE)) quiet=FALSE;
        if (!quiet) continue;
        enum Type types[3]={GetSpeciesType(sp,0),GetSpeciesType(sp,1),TYPE_MYSTERY};
        u32 entry=0;if (!SGTacticalType(types,TYPE_GHOST) || !SG135EntryCost(mon,types,&entry) || entry) continue;
        bool32 allowed=TRUE;u32 margin=65535;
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
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j))
                if (SGTacticalTypeModifier(GetMoveType(gBattleMons[f].moves[j]),types)!=0) allowed=FALSE;
            u32 hit=0;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (GetMonData(mon,MON_DATA_PP1+j)>=4)
            {
                enum Move m=GetMonData(mon,MON_DATA_MOVE1+j);
                if (SG129Plain(m) && IsBattleMoveSpecial(m) && !GetMovePriority(m) && !MoveMakesContact(m)
                    && !GetMoveAdditionalEffectCount(m) && !MoveIgnoresTargetAbility(m) && !IsSoundMove(m)
                    && !IsZMove(m) && !IsMaxMove(m) && SG133StableReserveType(mon,m)
                    && (!GetMoveAccuracy(m)||GetMoveAccuracy(m)==100)) hit=max(hit,SG320ReserveHit(mon,types,f,m));
            }
            /* Two separate full-current combined KOs after the entry turn;
             * three rounds of enemy PP, immunity to all modeled attacks. */
            if (!hit || hit+allyLow[f]<gBattleMons[f].hp) allowed=FALSE;
            else margin=min(margin,hit+allyLow[f]-gBattleMons[f].hp);
        }
        if (!allowed) continue;
        if (best==PARTY_SIZE || margin>bestMargin) {best=slot;bestMargin=margin;}
    }
    return best;
}
'''
anchor='static u32 SG276Reserve(enum BattlerId b)\n{';assert s.count(anchor)==1;s=s.replace(anchor,header+scope+body+'\n'+anchor)
a='slot=SG322SandReserve(b);return slot<PARTY_SIZE?slot:SG323OpeningReserve(b);';assert s.count(a)==1;s=s.replace(a,'slot=SG322SandReserve(b);if (slot<PARTY_SIZE) return slot;\n    slot=SG323OpeningReserve(b);return slot<PARTY_SIZE?slot:SG324GhostReserve(b);');o.write_text(s)
