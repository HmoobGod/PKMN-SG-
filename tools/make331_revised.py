from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='1582f5039baa5a7136d4bf5290fd4ce7db6a46c625f7de859fe9a1fa05118ba0';assert not o.exists();s=raw.decode()
# Use the existing native anchor and ordinary rank, only extend its admitted
# opponent-only special spread family within the new scoped clean context.
a='static bool32 SGTacticalRockSlideAnchor(enum BattlerId actor, enum BattlerId foe, enum Move move);';assert s.count(a)==1
s=s.replace(a,a+'\n#if defined(SG129_LAB_SWITCH)\nstatic bool32 SG331NewSpread(enum BattlerId actor,enum Move move);\n#endif')
a='        || (move != MOVE_ROCK_SLIDE && move != MOVE_SWIFT) || GetMoveTarget(move) != TARGET_BOTH';assert s.count(a)==1
s=s.replace(a,'''        || (move != MOVE_ROCK_SLIDE && move != MOVE_SWIFT
#if defined(SG129_LAB_SWITCH)
            && !SG331NewSpread(actor,move)
#endif
            ) || GetMoveTarget(move) != TARGET_BOTH''')
start=s.index('static bool32 SG328ScheduleScope(');end=s.index('\nstatic u32 SG328ScheduleRedirect(',start)
scope=s[start:end].replace('SG328ScheduleScope','SG331Scope').replace('SG328ScheduleQuiet','SG331Quiet')
# No existing scope is changed. These owned partner traits cannot alter
# special noncontact hit order or type/damage in the admitted clean family.
code=r'''
static bool32 SG331Quiet(enum BattlerId b,enum BattlerId h,enum Ability t)
{
    if (SG328ScheduleQuiet(b,h,t)) return TRUE;
    /* Burn immunity cannot affect this clean, no-secondary-effect family. */
    if ((b&1) && t==ABILITY_WATER_VEIL) return TRUE;
    return b==(h^2) && (t==ABILITY_CUTE_CHARM || t==ABILITY_FORCE_RETURN
        || t==ABILITY_OVERCOAT || t==ABILITY_LIMBER);
}
'''+scope+r'''
static bool32 SG331PlainSpread(enum BattlerId a,enum Move m)
{
    return m>MOVE_NONE && m<MOVES_COUNT && IsBattleMoveSpecial(m)
        && GetMoveEffect(m)==EFFECT_HIT && GetMoveTarget(m)==TARGET_BOTH
        && GetBattlerMoveTargetType(a,m)==TARGET_BOTH && GetMovePriority(m)==0
        && !MoveMakesContact(m) && !IsSoundMove(m) && GetMoveStrikeCount(m)<=1
        && !GetMoveAdditionalEffectCount(m) && !MoveIgnoresTargetAbility(m)
        && !MoveIgnoresTypeIfFlyingAndUngrounded(m) && !MoveIgnoresProtect(m)
        && !IsZMove(m) && !IsMaxMove(m) && SG133StableActiveType(a,m)
        && GetMovePower(m) && (!GetMoveAccuracy(m) || GetMoveAccuracy(m)==100);
}
/* Read-only certificate for a natural opponent-side spread move. Two
 * living targets receive the native spread factor even if the first dies.
 * For admission require positive damage, not a speculative KO. For healing
 * require a lower bound on BOTH independent full-current HP finishes. */
static u32 SG331SpreadLow(enum BattlerId a,enum BattlerId f,enum Move m)
{
    if (!SG331PlainSpread(a,m) || !SG253Legal(a,m) || !SGTacticalReachable(a,f,m)
        || SG143Accuracy(a,f,m)!=100 || SGTacticalAccuracy(a,f,m)!=100
        || SGTacticalRedirectRisk(a,f,m) || SGTacticalChargeExposure(a,f,m)
        || SGTacticalAttackCost(a,f,m,gBattleMons[f].hp)
        || SG132AdditionalBlock(f,m)
        || (SGTacticalTrait(f,ABILITY_THICK_FAT) && (GetMoveType(m)==TYPE_FIRE || GetMoveType(m)==TYPE_ICE))) return 0;
    enum Type at[3],ft[3];GetBattlerTypes(a,FALSE,at);GetBattlerTypes(f,FALSE,ft);
    u32 pw=SGTacticalMovePower(a,f,m);
    if (!pw || pw!=GetMovePower(m)) return 0;
    u32 atk=SGTacticalStat(a,STAT_SPATK),def=SGTacticalStat(f,STAT_SPDEF);
    if (!atk || !def) return 0;
    /* Floor each factor and deliberately omit all positive trait/field
     * damage credit, including Fairy Aura, reflected damage and crits. */
    u32 low=CalculateBaseDamage(pw,atk,gBattleMons[a].level,def);
    low=low*(u32)SGTacticalSpread(a,f,m)/4096;
    low=low*DMG_ROLL_PERCENT_LO/100;
    if (SGTacticalType(at,GetMoveType(m))) low=low*3/2;
    low=low*(u32)SGTacticalTypeModifier(GetMoveType(m),ft)/4096;
    low=low>2?low-2:0;
    return min(low,min(SG143DamageRollsMode(a,f,m,at,ft,pw,0,NULL,FALSE,FALSE).low,
        SGTacticalDamageRange(a,f,m,at,ft).low));
}
static bool32 SG331EnemyScope(void)
{
    for (u32 e=1;e<4;e+=2) if (IsBattlerAlive(e)) {
        bool32 known=FALSE;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(e,j)) {
            enum Move m=gBattleMons[e].moves[j];known=TRUE;
            if (!SG326Plain(e,m,FALSE) || GetMoveTarget(m)!=TARGET_SELECTED
                || SGTacticalRedirectRisk(e,0,m) || SGTacticalRedirectRisk(e,2,m)) return FALSE;
        }
        if (!known) return FALSE;
    }
    return TRUE;
}
static bool32 SG331NewSpread(enum BattlerId a,enum Move m)
{
    if (!IsOnPlayerSide(a) || !SG331PlainSpread(a,m) || !SG331Scope(a^2) || !SG331EnemyScope()) return FALSE;
    for (u32 f=1;f<4;f+=2) if (IsBattlerAlive(f) && !SG331SpreadLow(a,f,m)) return FALSE;
    return TRUE;
}
static u32 SG331MidSpreadDew(enum BattlerId h,enum Move attack)
{
    enum BattlerId a=h^2;
    if (!gBattleTurnCounter || SGDoubleLiveMask()!=15 || gAbsentBattlerFlags
        || !SG331PlainSpread(a,attack) || gLastMoves[a]!=attack || gLastResultingMoves[a]!=attack
        || !SG253Legal(h,MOVE_LIFE_DEW) || GetMoveEffect(MOVE_LIFE_DEW)!=EFFECT_LIFE_DEW
        || GetMoveTarget(MOVE_LIFE_DEW)!=TARGET_USER || GetBattlerMoveTargetType(h,MOVE_LIFE_DEW)!=TARGET_USER
        || GetMovePriority(MOVE_LIFE_DEW)!=0 || GetMoveAdditionalEffectCount(MOVE_LIFE_DEW)
        || gBattleMons[h].volatiles.healBlock || gBattleMons[a].volatiles.healBlock) return 0;
    u32 gain=0;
    for (u32 v=0;v<4;v+=2) {
        u32 hp=gBattleMons[v].hp,maxhp=gBattleMons[v].maxHP;
        if (!hp || !maxhp || hp>maxhp) return 0;
        gain+=min(maxhp/4,maxhp-hp);
    }
    /* No damage budget remains when both foes are certified to fall
     * before acting; still reject trivial heals to preserve PP. */
    if (gain<min(gBattleMons[h].maxHP,gBattleMons[a].maxHP)/8
        || !SG331Scope(h) || !SG331EnemyScope() || !SGTacticalAllyHealSafe(h,a)
        || SGTacticalRecoveryEarly(h,a,MOVE_LIFE_DEW,attack)) return 0;
    for (u32 v=0;v<4;v+=2) for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(v,j)) {
        enum Move m=gBattleMons[v].moves[j];
        if (v==h && m==MOVE_LIFE_DEW) continue;
        if (!SG326Plain(v,m,TRUE) && !SG331PlainSpread(v,m)) return 0;
    }
    for (u32 f=1;f<4;f+=2) {
        if (SG331SpreadLow(a,f,attack)<gBattleMons[f].hp || !SG274BeforeFoe(a,f,attack)) return 0;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j)
            && SGTacticalRecoveryEarly(h,f,MOVE_LIFE_DEW,gBattleMons[f].moves[j])) return 0;
    }
    return gain;
}
'''
a='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest';assert s.count(a)==1;s=s.replace(a,'\n'+code+a)
a='''        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
#endif
#if SG_RECONSTRUCTION_DOUBLE_NOTICE_ENABLED''';assert s.count(a)==1
b=r'''        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
    /* Midbattle: heal before one legal spread attack that finishes BOTH
     * current foes. Keep every older support/guard selection untouched. */
    if (gBattleTurnCounter && SGDoubleLiveMask()==15 && !gAbsentBattlerFlags
        && (forecast || prior) && (SG326Plain(battler,info->moves[bestSlot],TRUE)
            || SG331PlainSpread(battler,info->moves[bestSlot])))
    {
        u32 bestDew=0;u8 ds=bestSlot,dt=bestTarget;
        for (u32 h=0;h<4;h+=2) for (u32 i=0;i<MAX_MON_MOVES;i++) {
            if (gBattleMons[h].moves[i]!=MOVE_LIFE_DEW || !SGTacticalMovePPAvailable(h,i)) continue;
            enum BattlerId anchor=GetOpposingSideBattler(h^2);
            for (u32 j=0;j<MAX_MON_MOVES;j++) {
                enum Move m=gBattleMons[h^2].moves[j];u8 mine=battler==h?i:j,mt=battler==h?h:anchor;
                if (!SG331PlainSpread(h^2,m) || !SGTacticalMovePPAvailable(h^2,j)
                    || (r->unusableMask&(1u<<mine)) || !info->currentPp[mine]
                    || (prior && (prior->move!=(battler==h?m:MOVE_LIFE_DEW) || prior->target!=(battler==h?anchor:h)))) continue;
                u32 score=SG331MidSpreadDew(h,m);
                if (score>bestDew) {bestDew=score;ds=mine;dt=mt;}
            }
        }
        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
#endif
#if SG_RECONSTRUCTION_DOUBLE_NOTICE_ENABLED'''
s=s.replace(a,b);o.write_text(s)
