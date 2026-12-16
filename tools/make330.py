from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='2e888da1c57433f0fddcf463ce040dbc623e8b6571aefd04b2dea24577713b31';assert not o.exists();s=raw.decode()
code=r'''
/* A last-foe recovery opportunity is distinct from emergency survival:
 * neither owned battler should need to receive an attack. Use actual
 * remaining HP and the partner's native previous successful attack,
 * require a guaranteed earlier finish and heal before that finish. */
static u32 SG330FinishingDew(enum BattlerId h,enum BattlerId f,enum Move attack)
{
    enum BattlerId a=h^2,w=f^2;
    if (!gBattleTurnCounter || SGDoubleLiveMask()!=(5|(1u<<f))
        || gAbsentBattlerFlags!=(1u<<w) || gBattleMons[w].hp
        || !SG326Plain(a,attack,FALSE) || gLastMoves[a]!=attack || gLastResultingMoves[a]!=attack
        || !SG253Legal(h,MOVE_LIFE_DEW) || GetMoveEffect(MOVE_LIFE_DEW)!=EFFECT_LIFE_DEW
        || GetMoveTarget(MOVE_LIFE_DEW)!=TARGET_USER || GetBattlerMoveTargetType(h,MOVE_LIFE_DEW)!=TARGET_USER
        || GetMovePriority(MOVE_LIFE_DEW)!=0 || GetMoveAdditionalEffectCount(MOVE_LIFE_DEW)
        || gBattleMons[h].volatiles.healBlock || gBattleMons[a].volatiles.healBlock) return 0;
    u32 gain=0; bool32 full=FALSE;
    for (u32 v=0;v<4;v+=2) {
        u32 hp=gBattleMons[v].hp,maxhp=gBattleMons[v].maxHP;
        if (!hp || !maxhp || hp>maxhp || !(maxhp/4)) return 0;
        u32 amount=min(maxhp/4,maxhp-hp); gain+=amount;
        if (amount==maxhp/4) full=TRUE;
    }
    if (!full || !SG328ScheduleScope(h) || !SGTacticalAllyHealSafe(h,a)
        || SGTacticalRecoveryEarly(h,a,MOVE_LIFE_DEW,attack)) return 0;
    /* No other support options are displaced. The attack's own legality,
     * accuracy, minimum damage and timing are independently certified. */
    for (u32 v=0;v<4;v+=2) for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(v,j)) {
        enum Move m=gBattleMons[v].moves[j];
        if (v==h && m==MOVE_LIFE_DEW) continue;
        if (!SG326Plain(v,m,v==h)) return 0;
    }
    u32 lo,hi;
    if ((SGTacticalTrait(f,ABILITY_THICK_FAT) && (GetMoveType(attack)==TYPE_FIRE || GetMoveType(attack)==TYPE_ICE))
        || !SG273AttackRange(a,f,attack,&lo,&hi) || lo<gBattleMons[f].hp
        || !SG274BeforeFoe(a,f,attack)) return 0;
    bool32 known=FALSE;
    for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j)) {
        enum Move m=gBattleMons[f].moves[j];known=TRUE;
        if (!SG326Plain(f,m,FALSE) || GetMoveTarget(m)!=TARGET_SELECTED
            || SGTacticalRecoveryEarly(h,f,MOVE_LIFE_DEW,m)
            || SGTacticalRedirectRisk(f,h,m) || SGTacticalRedirectRisk(f,a,m)) return 0;
    }
    return known?gain:0;
}
'''
a='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest';assert s.count(a)==1;s=s.replace(a,'\n'+code+a)
a='sg137_selected:;\n#endif';assert s.count(a)==1
b=r'''sg137_selected:;
    /* A completed ordinary selection may be reconsidered only in this
     * clean 2v1 finishing scope. Earlier support/guard selections are
     * untouched. Match the actual partner receipt when already selected. */
    if (gBattleTurnCounter && (SGDoubleLiveMask()==7 || SGDoubleLiveMask()==13)
        && (forecast || prior) && SG326Plain(battler,info->moves[bestSlot],TRUE))
    {
        enum BattlerId f=IsBattlerAlive(1)?1:3;
        u32 bestDew=0;u8 ds=bestSlot,dt=bestTarget;
        for (u32 h=0;h<4;h+=2) for (u32 i=0;i<MAX_MON_MOVES;i++) {
            if (gBattleMons[h].moves[i]!=MOVE_LIFE_DEW || !SGTacticalMovePPAvailable(h,i)) continue;
            /* Do not replace a hitter's ordinary selection unless its
             * partner actually selected Life Dew or is not yet selected. */
            if (battler!=h && prior && (prior->move!=MOVE_LIFE_DEW || prior->target!=h)) continue;
            for (u32 j=0;j<MAX_MON_MOVES;j++) {
                enum Move m=gBattleMons[h^2].moves[j];u8 mine=battler==h?i:j,mt=battler==h?h:f;
                if (!SGTacticalMovePPAvailable(h^2,j) || (r->unusableMask&(1u<<mine)) || !info->currentPp[mine]
                    || (prior && (prior->move!=(battler==h?m:MOVE_LIFE_DEW) || prior->target!=(battler==h?f:h)))) continue;
                u32 score=SG330FinishingDew(h,f,m);
                if (score>bestDew) {bestDew=score;ds=mine;dt=mt;}
            }
        }
        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
#endif'''
s=s.replace(a,b);o.write_text(s)
