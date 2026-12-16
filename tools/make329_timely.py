from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='2410750edd0e99a5625d1b5f7e5b884f861b1420f167f0d47ef54c9543a77965';assert not o.exists();s=raw.decode()
code=r'''
/* Opening team recovery with two distinct, independently certified timely
 * finishes. Only one ordinary selected attack can resolve per enemy turn.
 * The partner must be able to KO each foe at full current HP with the same
 * legal, accurate move BEFORE every available enemy action. Charge the
 * other foe's entire critical hit on turn one; no favorable targeting,
 * reflected damage, chip, future healing, or favorable roll credit.
 * Both owned battlers survive the charge even without the heal. */
static u32 SG329TimelyDew(enum BattlerId h,enum BattlerId f,enum Move attack,u32 app)
{
    enum BattlerId a=h^2,w=f^2;
    if (gBattleTurnCounter || SGDoubleLiveMask()!=15 || app<2 || !SG326Plain(a,attack,FALSE)
        || !SG253Legal(h,MOVE_LIFE_DEW) || GetMoveEffect(MOVE_LIFE_DEW)!=EFFECT_LIFE_DEW
        || GetMoveTarget(MOVE_LIFE_DEW)!=TARGET_USER || GetBattlerMoveTargetType(h,MOVE_LIFE_DEW)!=TARGET_USER
        || GetMovePriority(MOVE_LIFE_DEW)!=0 || GetMoveAdditionalEffectCount(MOVE_LIFE_DEW)
        || gBattleMons[h].volatiles.healBlock || gBattleMons[a].volatiles.healBlock) return 0;
    u32 gain=0;
    for (u32 v=0;v<4;v+=2) {
        u32 hp=gBattleMons[v].hp,maxhp=gBattleMons[v].maxHP;
        if (!hp || !maxhp || !maxhp/4 || maxhp/4>maxhp-hp) return 0;
        gain+=maxhp/4;
    }
    if (!SG328ScheduleScope(h) || !SGTacticalAllyHealSafe(h,a)
        || SGTacticalRecoveryEarly(h,a,MOVE_LIFE_DEW,attack)) return 0;
    for (u32 v=0;v<4;v+=2) for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(v,j)) {
        enum Move m=gBattleMons[v].moves[j];
        if (v==h && m==MOVE_LIFE_DEW) continue;
        if (!SG326Plain(v,m,v==h)) return 0;
    }
    u32 peak[4][4]={{0}};
    for (u32 e=1;e<4;e+=2) {
        u32 lo,hi;bool32 known=FALSE;
        if ((SGTacticalTrait(e,ABILITY_THICK_FAT) && (GetMoveType(attack)==TYPE_FIRE || GetMoveType(attack)==TYPE_ICE))
            || !SG273AttackRange(a,e,attack,&lo,&hi) || lo<gBattleMons[e].hp
            || !SG274BeforeFoe(a,e,attack)) return 0;
        enum Type et[3];GetBattlerTypes(e,FALSE,et);
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(e,j)) {
            enum Move m=gBattleMons[e].moves[j];enum Type t=GetMoveType(m);u32 pw=GetMovePower(m);
            known=TRUE;
            if (!SG326Plain(e,m,FALSE) || GetMoveTarget(m)!=TARGET_SELECTED || gBattleMons[e].pp[j]<2
                || SGTacticalRecoveryEarly(h,e,MOVE_LIFE_DEW,m)) return 0;
            for (u32 v=0;v<4;v+=2) {
                if (SGTacticalRedirectRisk(e,v,m) || SGTacticalMovePower(e,v,m)!=pw) return 0;
                enum Type vt[3];GetBattlerTypes(v,FALSE,vt);
                uq4_12_t mod=SGTacticalTypeModifier(t,vt);
                if (!mod) continue;
                u32 atk=SGTacticalEnemyAttack(e,FALSE,SGTacticalStat(e,STAT_SPATK));
                u32 def=SGTacticalStat(v,STAT_SPDEF),power=SGTacticalEnemyPower(e,m,t,pw);
                if (!atk || !def || !power) return 0;
                u32 d=CalculateBaseDamage(power,atk,gBattleMons[e].level,def);
                d=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*d+1)/2:2*d;
                if (SGTacticalType(et,t)) d=(3*d+1)/2;
                d=(d*(u32)mod+4095)/4096+4;
                d=max(d,SG143DamageRollsMode(e,v,m,et,vt,pw,0,NULL,TRUE,FALSE).high+4);
                peak[e][v]=max(peak[e][v],d);
            }
        }
        if (!known) return 0;
    }
    /* Both timely KOs must be independently proved. The first foe is
     * removed before its action. Do not credit the first-turn damage of
     * the second foe as chip; its KO also uses full current HP. */
    if (peak[w][0]>=gBattleMons[0].hp || peak[w][2]>=gBattleMons[2].hp) return 0;
    u32 cost=max(peak[w][0],peak[w][2]);
    if (cost>=gain) return 0;
    return 1+gain-cost;
}
'''.replace('!maxhp/4','!(maxhp/4)')
a='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest';assert s.count(a)==1;s=s.replace(a,'\n'+code+a)
a='    if (forecast) SG134AllocateBlockedPartner(battler, info, r->unusableMask, &bestSlot, &bestTarget);'
b=r'''
    /* Only an opening ordinary attack may be reconsidered. If the other
     * actor has selected, match its actual move and target, not a forecast. */
    if (!gBattleTurnCounter && SGDoubleLiveMask()==15 && (forecast || prior)
        && SG326Plain(battler,info->moves[bestSlot],TRUE))
    {
        u32 bestDew=0;u8 ds=bestSlot,dt=bestTarget;
        for (u32 h=0;h<4;h+=2) for (u32 i=0;i<MAX_MON_MOVES;i++) {
            if (gBattleMons[h].moves[i]!=MOVE_LIFE_DEW || !SGTacticalMovePPAvailable(h,i)) continue;
            for (u32 j=0;j<MAX_MON_MOVES;j++) for (u32 f=1;f<4;f+=2) {
                enum Move m=gBattleMons[h^2].moves[j];u8 mine=battler==h?i:j,mt=battler==h?h:f;
                if (!SGTacticalMovePPAvailable(h^2,j) || (r->unusableMask&(1u<<mine)) || !info->currentPp[mine]
                    || (prior && (prior->move!=(battler==h?m:MOVE_LIFE_DEW) || prior->target!=(battler==h?f:h)))) continue;
                u32 score=SG329TimelyDew(h,f,m,gBattleMons[h^2].pp[j]);
                if (score>bestDew) {bestDew=score;ds=mine;dt=mt;}
            }
        }
        if (bestDew) {bestSlot=ds;bestTarget=dt;goto sg137_selected;}
    }
'''
assert s.count(a)==1;s=s.replace(a,a+'\n'+b);o.write_text(s)
