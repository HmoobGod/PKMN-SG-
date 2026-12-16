from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='b4f2b0c73a3008ef6dae8b62782aa0214ec378176504aba661ed753b96b17345';assert not o.exists();s=raw.decode()
# Independent fallback after existing accepted pair logic. The helper's native
# redirection is the protection, not a reserve switch or a target prediction.
code=r'''
/* Patch326: protected offensive continuation with a native Follow Me user.
 * Charge a whole Follow Me and attack PP per projected round. Revalidate the
 * remaining full-current HP, actual prior receipt and native limits every turn.
 * No future damage to the helper, chip from the helper, flinch or enemy target credit. */
static bool32 SG326Quiet(enum BattlerId b,enum BattlerId h,enum Ability t)
{
    switch (t) {
    case ABILITY_NONE: case ABILITY_SAND_VEIL: case ABILITY_STRONG_JAW:
    case ABILITY_UNSTOPPABLE: case ABILITY_KEEN_EYE: case ABILITY_SWIFT_SWIM:
    case ABILITY_SOUNDPROOF: return TRUE;
    /* Noncontact attack family, clean weather. The immune helper cannot
     * trigger damage-return or contact effects; no Fairy Aura damage credit. */
    case ABILITY_POISON_POINT: return (b&1)!=0;
    case ABILITY_CUTE_CHARM: case ABILITY_FORCE_RETURN: case ABILITY_FAIRY_AURA:
    case ABILITY_PIXILATE: return b==h; /* status redirection unaffected, no alternate attack damage credit */
    default: return FALSE;
    }
}
static bool32 SG326Plain(enum BattlerId b,enum Move m,bool32 spread)
{
    enum MoveTarget target=GetMoveTarget(m);
    return m>MOVE_NONE && m<MOVES_COUNT && IsBattleMoveSpecial(m)
        && GetMoveEffect(m)==EFFECT_HIT && (target==TARGET_SELECTED || (spread && target==TARGET_BOTH))
        && GetBattlerMoveTargetType(b,m)==target && GetMovePriority(m)==0
        && !MoveMakesContact(m) && !IsSoundMove(m) && GetMoveType(m)!=TYPE_FAIRY
        && GetMoveStrikeCount(m)<=1 && !GetMoveAdditionalEffectCount(m)
        && !MoveIgnoresTargetAbility(m) && !MoveIgnoresTypeIfFlyingAndUngrounded(m)
        && !MoveIgnoresProtect(m) && !IsZMove(m) && !IsMaxMove(m)
        && (SG133StableActiveType(b,m) || (spread && GetMoveType(m)==TYPE_NORMAL && SGTacticalTrait(b,ABILITY_PIXILATE)))
        && GetMovePower(m) && (!GetMoveAccuracy(m) || GetMoveAccuracy(m)==100);
}
static bool32 SG326Scope(enum BattlerId h)
{
    if (gBattlersCount!=4 || !IsBattlerAlive(0) || !IsBattlerAlive(2)
        || (!IsBattlerAlive(1) && !IsBattlerAlive(3))
        || CountUsablePartyMons(0) || CountUsablePartyMons(1)
        || !SGDoubleScope(0) || !SGDoubleScope(2)
        || gChosenActionByBattler[0]==B_ACTION_SWITCH || gChosenActionByBattler[2]==B_ACTION_SWITCH
        || gBattleWeather || gFieldStatuses || gSideStatuses[0] || gSideStatuses[1]
        || B_AFFECTION_MECHANICS || (B_FLAG_INVERSE_BATTLE && FlagGet(B_FLAG_INVERSE_BATTLE))
        || GetConfig(B_CRIT_CHANCE)<GEN_2 || GetConfig(B_BADGE_BOOST)==GEN_3
        || gSideTimers[0].followmeTimer || gSideTimers[1].followmeTimer) return FALSE;
    for (u32 b=0;b<4;b++) {
        if (!IsBattlerAlive(b)) {
            if (!(b&1) || !(gAbsentBattlerFlags&(1u<<b)) || gBattleMons[b].hp) return FALSE;
            continue;
        }
        if (!SGDoubleGimmickAllowed(b) || SG140OrderUncertain(b) || !SG326Quiet(b,h,gBattleMons[b].ability)
            || gBattleMons[b].status1 || gBattleMons[b].volatiles.confusionTurns
            || gBattleMons[b].volatiles.gastroAcid || gBattleMons[b].volatiles.overwrittenAbility
            || gBattleMons[b].volatiles.substitute || gBattleMons[b].volatiles.transformed
            || gBattleMons[b].volatiles.imprison || gBattleMons[b].volatiles.multipleTurns
            || gBattleMons[b].volatiles.rechargeTimer || gBattleMons[b].volatiles.semiInvulnerable!=STATE_NONE
            || gBattleMons[b].volatiles.disabledMove || gBattleMons[b].volatiles.encoreTimer
            || gBattleMons[b].volatiles.tauntTimer || gBattleMons[b].volatiles.torment
            || gBattleMons[b].volatiles.throatChopTimer || SGTacticalPendingDamage(b) || SGTacticalResidualCost(b)
            || gBattleStruct->battlerState[b].isFirstTurn==2) return FALSE;
        for (u32 j=0;j<ARRAY_COUNT(gBattleMons[b].innates);j++)
            if (!SG326Quiet(b,h,gBattleMons[b].innates[j])) return FALSE;
        for (u32 j=0;j<MAX_MON_ITEMS;j++) if (gBattleMons[b].items[j]!=ITEM_NONE) return FALSE;
        for (u32 j=0;j<NUM_BATTLE_STATS;j++) if (gBattleMons[b].statStages[j]!=DEFAULT_STAT_STAGE) return FALSE;
        if ((b&1) && gBattleMons[b].hp!=SGTacticalFocusHP(b)) return FALSE;
    }
    return TRUE;
}
static u32 SG326Redirect(enum BattlerId h,enum BattlerId f,enum Move attack,u32 app,u32 hpp)
{
    enum BattlerId a=h^2;
    if (!SG326Scope(h) || !SG253Legal(h,MOVE_FOLLOW_ME) || GetMoveEffect(MOVE_FOLLOW_ME)!=EFFECT_FOLLOW_ME
        || GetBattlerMoveTargetType(h,MOVE_FOLLOW_ME)!=TARGET_USER || GetMovePriority(MOVE_FOLLOW_ME)<=0
        || IsPowderMove(MOVE_FOLLOW_ME) || !SG326Plain(a,attack,FALSE)) return 0;
    /* Preserve other support/priority alternatives; no hidden choices. */
    for (u32 b=0;b<4;b+=2) for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(b,j)) {
        enum Move m=gBattleMons[b].moves[j];
        if (b==h && m==MOVE_FOLLOW_ME) continue;
        if (!SG326Plain(b,m,b==h)) return 0;
    }
    enum Type ht[3],at[3];GetBattlerTypes(h,FALSE,ht);GetBattlerTypes(a,FALSE,at);
    u32 rounds=0,first=0,oppPP=65535;bool32 pressure=FALSE;
    for (u32 e=1;e<4;e+=2) if (IsBattlerAlive(e)) {
        enum Type et[3];GetBattlerTypes(e,FALSE,et);
        u32 lo,hi;bool32 known=FALSE;
        if (!SG273AttackRange(a,e,attack,&lo,&hi) || !lo) return 0;
        u32 need=(gBattleMons[e].hp+lo-1)/lo;rounds+=need;if (e==f) first=need;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(e,j)) {
            enum Move m=gBattleMons[e].moves[j];known=TRUE;oppPP=min(oppPP,gBattleMons[e].pp[j]);
            if (!SG326Plain(e,m,FALSE) || GetMoveTarget(m)!=TARGET_SELECTED
                || SGTacticalTypeModifier(GetMoveType(m),ht)!=0
                || SGTacticalRedirectRisk(e,h,m) || SGTacticalRedirectRisk(e,a,m)
                || SGTacticalRecoveryEarly(h,e,MOVE_FOLLOW_ME,m)
                || SGTacticalTrait(e,ABILITY_STALWART) || SGTacticalTrait(e,ABILITY_PROPELLER_TAIL)
                || SGTacticalMovePower(e,a,m)!=GetMovePower(m)) return 0;
            /* A severe direct threat acting before either ordinary attacker
             * justifies protection. No assumption that it will pick the ally. */
            if (SGTacticalEffectiveSpeed(e)>max(SGTacticalEffectiveSpeed(h),SGTacticalEffectiveSpeed(a))) {
                u32 low=min(SGTacticalDamageRange(e,a,m,et,at).low,
                    SG143DamageRollsMode(e,a,m,et,at,GetMovePower(m),0,NULL,FALSE,FALSE).low);
                if (2*low>=gBattleMons[a].hp && low) pressure=TRUE;
            }
        }
        if (!known) return 0;
    }
    if (!pressure || !first || rounds>4 || hpp<rounds || app<rounds || oppPP<rounds) return 0;
    return 1000-rounds*10-first;
}
'''.replace('enum MoveTarget target=','u32 target=')
anchor='bool32 SGReconstructionConsumeDoubleMoveRequest(enum BattlerId battler, u8 *slot, u8 *target)\n{'
assert s.count(anchor)==1
s=s.replace(anchor,'#if defined(SG129_LAB_SWITCH)\n'+code+'\n#endif\n'+anchor)
block=r'''
    /* Cheap family admission before new protection search. Earlier accepted
     * selections which jump to sg137_selected still take precedence. */
    if (!sg293EarlierDrop && !screenFound && (forecast || prior))
    {
        u32 best=0;
        for (u32 h=0;h<4;h+=2) for (u32 i=0;i<MAX_MON_MOVES;i++)
        {
            if (gBattleMons[h].moves[i]!=MOVE_FOLLOW_ME || !SGTacticalMovePPAvailable(h,i)) continue;
            for (u32 j=0;j<MAX_MON_MOVES;j++) for (u32 f=1;f<4;f+=2)
            {
                enum Move m=gBattleMons[h^2].moves[j];u8 mine=battler==h?i:j,mt=battler==h?h:f;
                if (!IsBattlerAlive(f) || !SGTacticalMovePPAvailable(h^2,j)
                    || (r->unusableMask&(1u<<mine)) || !info->currentPp[mine]
                    || (prior && (prior->move!=(battler==h?m:MOVE_FOLLOW_ME) || prior->target!=(battler==h?f:h)))) continue;
                u32 score=SG326Redirect(h,f,m,gBattleMons[h^2].pp[j],gBattleMons[h].pp[i]);
                if (score>best) {best=score;bestSlot=mine;bestTarget=mt;}
            }
        }
    }
'''
anchor2='sg137_selected:;\n#endif';assert s.count(anchor2)==1;s=s.replace(anchor2,block+anchor2);o.write_text(s)
