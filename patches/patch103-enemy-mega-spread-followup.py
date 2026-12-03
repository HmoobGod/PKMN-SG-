from pathlib import Path
p=Path('/tmp/p97/root/source/src/battle_util.c');s=p.read_text(); before=s
needle='static bool32 SGDoubleScope(enum BattlerId battler)'
helper='''/* Patch103: ordinary trainer doubles may face a completed opponent Mega.
 * Native active party gimmick and live form must agree; player gimmicks,
 * pending activation (outer gates), transformed copies, and all other
 * gimmicks remain outside Smart Auto's admitted context. */
static bool32 SGDoubleGimmickAllowed(enum BattlerId battler)
{
    if (battler >= 4 || gBattleStruct == NULL || gBattlerPartyIndexes[battler] >= PARTY_SIZE)
        return FALSE;
    enum Gimmick gimmick = GetActiveGimmick(battler);
    if (gimmick == GIMMICK_NONE) return TRUE;
    return gimmick == GIMMICK_MEGA && (battler & 1) && !IsOnPlayerSide(battler)
        && gBattlersCount == 4 && (gBattleTypeFlags & BATTLE_TYPE_DOUBLE)
        && gBattleMons[battler].species > SPECIES_NONE && gBattleMons[battler].species < NUM_SPECIES
        && IsBattlerMegaEvolved(battler);
}

'''
# Helper used in common tactical code regardless of double gate compilation; move before #if.
insert=s.index('#if SG_RECONSTRUCTION_TRAINER_DOUBLE_ENABLED\nstruct SGDoubleReceipt');s=s[:insert]+helper+s[insert:]
# Context and notice checks only, not singles or absent Future Sight source special witness.
a=s.index(needle);b=s.index('#endif\n\n/* This is a dialogue-only witness',a);s=s[:a]+s[a:b].replace('GetActiveGimmick(i) != GIMMICK_NONE','!SGDoubleGimmickAllowed(i)')+s[b:]
a=s.index('static bool32 SGDoubleNoticeContextInternal(');b=s.index('bool32 SGReconstructionTrainerNoticeScope',a);section=s[a:b];n=section.count('GetActiveGimmick(i) != GIMMICK_NONE');assert n==7,n;s=s[:a]+section.replace('GetActiveGimmick(i) != GIMMICK_NONE','!SGDoubleGimmickAllowed(i)')+s[b:]
# Reuse the existing conservative damage, stage-drop, speed and cooperative scoring with native Mega stats.
# Direct foe-only and all-battler checks in tactical code retain other guards; do not modify owned actor checks.
a=s.index('static bool32 SGTacticalReachable(');b=s.index('bool32 SGReconstructionConsumeMoveRequest(',a);section=s[a:b];section=section.replace('GetActiveGimmick(foe) != GIMMICK_NONE','!SGDoubleGimmickAllowed(foe)').replace('GetActiveGimmick(i) != GIMMICK_NONE','!SGDoubleGimmickAllowed(i)').replace('GetActiveGimmick(b) != GIMMICK_NONE','!SGDoubleGimmickAllowed(b)');s=s[:a]+section+s[b:]
# Support-only partner may have only a legal spread attack; recognize the exact existing Rock Slide
# admission independently of anchor so both actual foes can benefit from support. No speculative choice.
needle='static u32 SGTacticalTeamFollowupCategories(enum BattlerId actor, enum BattlerId foe)'
insert=s.index(needle);s=s[:insert]+'''static bool32 SGTacticalRockSlideAnchor(enum BattlerId actor, enum BattlerId foe, enum Move move);

/* A spread follow-up is a possible damaging option, never a promised
 * partner choice or a second direct attack receipt. */
static bool32 SGTacticalSpreadFollowup(enum BattlerId partner, enum BattlerId foe, enum Move move,
                                      const enum Type ownTypes[3])
{
    if (!IsBattlerAlive(foe) || !SGTacticalReachable(partner, foe, move)
        || (!SGTacticalRockSlideAnchor(partner, foe, move)
            && !SGTacticalRockSlideAnchor(partner, foe ^ 2, move))) return FALSE;
    enum Type types[3];
    GetBattlerTypes(foe, FALSE, types);
    for (u32 i = 0; i < ARRAY_COUNT(types); i++)
        if (types[i] == TYPE_NONE || types[i] >= TYPE_STELLAR) return FALSE;
    return SGTacticalDamageRange(partner, foe, move, ownTypes, types).high != 0;
}

'''+s[insert:]
old='if (!SGTacticalEnemyMoveAvailable(partner, i) || !SGTacticalPlainRange(partner, foe, m, types).high) continue;';new='''if (!SGTacticalEnemyMoveAvailable(partner, i)
            || (!SGTacticalPlainRange(partner, foe, m, types).high
                && !SGTacticalSpreadFollowup(partner, foe, m, types))) continue;''';assert s.count(old)==1;s=s.replace(old,new)
p.write_text(s)
