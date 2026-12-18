"""Last-priority withdrawal under concentrated special pressure."""
import hashlib,sys
from pathlib import Path
p,q=map(Path,sys.argv[1:])
assert hashlib.sha256(p.read_bytes()).hexdigest()=='9487e0402cef7b65000a26e45bf02fac694f1d42ab21224ce147c52fd1d586fb'
s=p.read_text()
a=s.index('static bool32 SG331ScopeMode(');z=s.index('static bool32 SG331Scope(',a)
t=s[a:z].replace('|| CountUsablePartyMons(0) ||','|| (scopeMode!=11 && CountUsablePartyMons(0)) ||')
t=t.replace('|| gChosenActionByBattler[0]==B_ACTION_SWITCH || gChosenActionByBattler[2]==B_ACTION_SWITCH','|| (scopeMode!=11 && (gChosenActionByBattler[0]==B_ACTION_SWITCH || gChosenActionByBattler[2]==B_ACTION_SWITCH))')
for v in ['gBattleMons[b].ability','gBattleMons[b].innates[j]']:
 k=f'!SG331Quiet(b,h,{v})'
 assert t.count(k)==1
 t=t.replace(k,k+f' && !(scopeMode==11 && SG346Quiet({v}))')
s=s[:a]+'''/* No weather, status, contact by foes, healing or terrain in this
 * withdrawal family. No credit for Blaze, Overgrow or Sturdy. */
static bool32 SG346Quiet(enum Ability t)
{
    switch(t) {
    case ABILITY_NONE: case ABILITY_BLAZE: case ABILITY_FLAME_BODY:
    case ABILITY_SWIFT_SWIM: case ABILITY_STURDY: case ABILITY_LEAF_GUARD:
    case ABILITY_NATURAL_CURE: case ABILITY_OVERCOAT: case ABILITY_SHARPNESS:
    case ABILITY_OVERGROW: case ABILITY_THICK_FAT: case ABILITY_SLUSH_RUSH:
    case ABILITY_WATER_VEIL: return TRUE;
    default:return FALSE;
    }
}
'''+t+s[z:]
k='static u32 SG276Reserve(enum BattlerId b)\n{'
assert s.count(k)==1
s=s.replace(k,'''/* One exposed ally can withdraw while its partner independently
 * threatens the immediate finish. Budget two complete critical rounds
 * with both foes present, even if that finish never occurs. */
static u32 SG346WaterCost(enum BattlerId f,u32 power,u32 def,const enum Type types[3])
{
    u32 atk=SGTacticalEnemyAttack(f,FALSE,SGTacticalStat(f,STAT_SPATK));
    if (!atk || !def || !power) return 65535;
    u32 d=CalculateBaseDamage(power,atk,gBattleMons[f].level,def);
    if (d>=65535) return 65535;
    d=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*d+1)/2:2*d;
    d=(3*d+1)/2; /* budget STAB even if unavailable */
    return (d*(u32)SGTacticalTypeModifier(TYPE_WATER,types)+4095)/4096+4;
}
static u32 SG346Cover(enum BattlerId h)
{
    enum BattlerId a=h^2;
    if (!gBattleTurnCounter || SGDoubleLiveMask()!=15 || gAbsentBattlerFlags
        || gBattleMons[h].hp>=gBattleMons[h].maxHP || CountUsablePartyMons(0)!=1
        || gChosenActionByBattler[a]==B_ACTION_SWITCH) return PARTY_SIZE;
    const struct SGDoubleReceipt *r=SGDoubleReceiptFor(h), *ar=SGDoubleReceiptFor(a);
    struct SGTacticalPlan prior;
    if (!r || !ar || !SGDoubleSameContext(h,r)
        || (r->phase!=SG_RECEIPT_FIGHT && r->phase!=SG_RECEIPT_SWITCH)
        || (ar->phase==SG_RECEIPT_MANUAL && !SGDoubleTacticalPlan(h,r,&prior))
        || !CanBattlerEscape(h) || !SG331ScopeMode(h,11) || !SG331EnemyScope()) return PARTY_SIZE;
    for (u32 b=0;b<4;b++) {
        if (!SG346Quiet(gBattleMons[b].ability)) return PARTY_SIZE;
        for (u32 i=0;i<ARRAY_COUNT(gBattleMons[b].innates);i++)
            if (!SG346Quiet(gBattleMons[b].innates[i])) return PARTY_SIZE;
    }
    enum Type ht[3],at[3];GetBattlerTypes(h,FALSE,ht);GetBattlerTypes(a,FALSE,at);
    if (SGTacticalTypeModifier(TYPE_WATER,ht)<=4096 || SGTacticalTypeModifier(TYPE_WATER,at)>2048) return PARTY_SIZE;
    enum Move support=MOVE_NONE;
    for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(a,j)) {
        enum Move m=gBattleMons[a].moves[j];
        if (support || !SG326Plain(a,m,FALSE) || GetMoveType(m)!=TYPE_GRASS
            || IsWindMove(m) || IsSlicingMove(m) || gBattleMons[a].pp[j]<3 || !SG253Legal(a,m)) return PARTY_SIZE;
        support=m;
    }
    if (!support || gLastResultingMoves[a]!=support || gLastMoves[a]!=support
        || !SG342Plain(h,gLastMoves[h],FALSE,FALSE,TRUE)
        || gLastResultingMoves[h]!=gLastMoves[h]) return PARTY_SIZE;
    u32 cost=0,low[4]={0},power[4]={0};bool32 danger=FALSE,finish=FALSE;
    for (u32 f=1;f<4;f+=2) {
        enum Type ft[3];GetBattlerTypes(f,FALSE,ft);
        u32 high=0,peak=0,worst=0;
        if (!SG273AttackRange(a,f,support,&low[f],&high) || SG132AdditionalBlock(f,support)
            || !SG274BeforeFoe(a,f,support) || low[f]<=2) return PARTY_SIZE;
        low[f]-=2;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j)) {
            enum Move m=gBattleMons[f].moves[j];u32 pw=GetMovePower(m);
            if (GetMoveType(m)!=TYPE_WATER || !pw || IsWindMove(m) || IsSlicingMove(m)
                || GetMoveAccuracy(m)!=100 || SG143Accuracy(f,h,m)!=100
                || SGTacticalMovePower(f,h,m)!=pw || SGTacticalMovePower(f,a,m)!=pw
                || SGTacticalEnemyPower(f,m,TYPE_WATER,pw)!=pw) return PARTY_SIZE;
            power[f]=max(power[f],pw);
            worst=max(worst,SG143DamageRollsMode(f,a,m,ft,at,pw,0,NULL,TRUE,FALSE).high+4);
            if (SGTacticalDamageRange(f,h,m,ft,ht).high>=gBattleMons[h].hp) danger=TRUE;
        }
        if (!power[f]) return PARTY_SIZE;
        cost+=max(worst,SG346WaterCost(f,power[f],SGTacticalStat(a,STAT_SPDEF),at));
        /* Include every available attack, even the normally excluded
         * drain, when vetoing a possible second timely KO. */
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(h,j)) {
            enum Move m=gBattleMons[h].moves[j];
            if (!SG129Plain(m) && GetMoveEffect(m)!=EFFECT_ABSORB) return PARTY_SIZE;
            if (!IsBattleMovePhysical(m) || !MoveMakesContact(m) || GetMovePriority(m)
                || GetMoveTarget(m)!=TARGET_SELECTED || GetMoveStrikeCount(m)>1 || GetMoveAdditionalEffectCount(m)
                || (GetMoveType(m)!=TYPE_NORMAL && GetMoveType(m)!=TYPE_BUG)
                || !SG133StableActiveType(h,m) || SG132AdditionalBlock(f,m) || !SG253Legal(h,m)
                || (IsSlicingMove(m) && SGTacticalTrait(h,ABILITY_SHARPNESS))) return PARTY_SIZE;
            peak=max(peak,SGTacticalDamageRange(h,f,m,ht,ft).high+4);
        }
        if (!peak) return PARTY_SIZE;
        if (low[f]>=gBattleMons[f].hp) {
            if (finish || (ar->phase==SG_RECEIPT_MANUAL && prior.target!=f)) return PARTY_SIZE;
            finish=TRUE;
        } else if (peak+high+4>=gBattleMons[f].hp) return PARTY_SIZE;
    }
    if (!danger || !finish || 2*cost>=gBattleMons[a].hp) return PARTY_SIZE;
    for (u32 i=0;i<PARTY_SIZE;i++) {
        if (i==gBattlerPartyIndexes[0] || i==gBattlerPartyIndexes[2]) continue;
        struct Pokemon *mon=&gPlayerParty[i];u32 sp=GetMonData(mon,MON_DATA_SPECIES);
        if (!sp || sp>=NUM_SPECIES || GetMonData(mon,MON_DATA_IS_EGG)) continue;
        u32 hp=GetMonData(mon,MON_DATA_HP),lv=GetMonData(mon,MON_DATA_LEVEL);
        if (!hp || hp!=GetMonData(mon,MON_DATA_MAX_HP) || GetMonData(mon,MON_DATA_STATUS)
            || GetMonData(mon,MON_DATA_HELD_ITEM) || GetMonData(mon,MON_DATA_HELD_ITEM_TWO)
            || !SG346Quiet(GetMonAbility(mon))) continue;
        for (u32 k=1;k<=MAX_MON_INNATES;k++)
            if (IsInnateUnlockedByLevel(k,lv) && !SG346Quiet(GetSpeciesInnate(sp,k))) return PARTY_SIZE;
        enum Type types[3]={GetSpeciesType(sp,0),GetSpeciesType(sp,1),TYPE_MYSTERY};
        u32 entry=0,spent=0;enum Move hit=MOVE_NONE;
        if (!SG135EntryCost(mon,types,&entry) || entry || SGTacticalTypeModifier(TYPE_WATER,types)>2048) continue;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (GetMonData(mon,MON_DATA_PP1+j)) {
            enum Move m=GetMonData(mon,MON_DATA_MOVE1+j);
            if (hit || !SG129Plain(m) || GetMoveType(m)!=TYPE_GRASS || !IsBattleMoveSpecial(m)
                || GetMovePriority(m) || MoveMakesContact(m) || GetMoveAdditionalEffectCount(m)
                || IsWindMove(m) || IsSlicingMove(m) || IsSoundMove(m) || MoveIgnoresTargetAbility(m)
                || IsZMove(m) || IsMaxMove(m) || !SG133StableReserveType(mon,m)
                || GetMoveAccuracy(m) || GetMonData(mon,MON_DATA_PP1+j)<3) return PARTY_SIZE;
            hit=m;
        }
        if (!hit) return PARTY_SIZE;
        for (u32 f=1;f<4;f+=2) {
            spent+=SG346WaterCost(f,power[f],GetMonData(mon,MON_DATA_SPDEF),types);
            u32 damage=SG320ReserveHit(mon,types,f,hit);
            if (damage<=2 || damage-2+low[f]<gBattleMons[f].hp) return PARTY_SIZE;
        }
        if (2*spent<hp) return i;
    }
    return PARTY_SIZE;
}
'''+k)
k='slot=SG324GhostReserve(b);return slot<PARTY_SIZE?slot:SG325DarkReserve(b);'
assert s.count(k)==1
s=s.replace(k,'slot=SG324GhostReserve(b);if (slot<PARTY_SIZE) return slot;\n    slot=SG325DarkReserve(b);return slot<PARTY_SIZE?slot:SG346Cover(b);')
q.write_text(s)
