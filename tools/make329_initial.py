from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='2410750edd0e99a5625d1b5f7e5b884f861b1420f167f0d47ef54c9543a77965';assert not o.exists();s=raw.decode()
code=r'''
/* Independent non-emergency opening team-heal opportunity. The certificate
 * is not needed for survival: both current HP pools independently cover all
 * scheduled critical pressure even without the heal. Compare the sum of the
 * immediate capped heals with the full damage budget for the slower plan.
 * No prior chip, reflected damage, favorable targeting, early KO or future
 * healing credit. Only clean ordinary special, single-target enemy attacks. */
static u32 SG329DewOpportunity(enum BattlerId h,enum BattlerId f,enum Move attack,u32 app)
{
    enum BattlerId a=h^2;
    if (gBattleTurnCounter || SGDoubleLiveMask()!=15 || !SG326Plain(a,attack,FALSE)
        || !SG253Legal(h,MOVE_LIFE_DEW) || GetMoveEffect(MOVE_LIFE_DEW)!=EFFECT_LIFE_DEW
        || GetMoveTarget(MOVE_LIFE_DEW)!=TARGET_USER || GetBattlerMoveTargetType(h,MOVE_LIFE_DEW)!=TARGET_USER
        || GetMovePriority(MOVE_LIFE_DEW)!=0 || GetMoveAdditionalEffectCount(MOVE_LIFE_DEW)
        || gBattleMons[h].volatiles.healBlock || gBattleMons[a].volatiles.healBlock) return 0;
    u32 gain=0;
    for (u32 v=0;v<4;v+=2) {
        u32 hp=gBattleMons[v].hp,maxhp=gBattleMons[v].maxHP;
        if (!hp || !maxhp || maxhp/4>maxhp-hp) return 0;
        gain+=maxhp/4;
    }
    if (!SG328ScheduleScope(h) || !SGTacticalAllyHealSafe(h,a)
        || SGTacticalRecoveryEarly(h,a,MOVE_LIFE_DEW,attack)) return 0;
    /* No competing guard, buff, status or switching options displaced. */
    for (u32 v=0;v<4;v+=2) for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(v,j)) {
        enum Move m=gBattleMons[v].moves[j];
        if (v==h && m==MOVE_LIFE_DEW) continue;
        if (!SG326Plain(v,m,v==h)) return 0;
    }
    u32 needs[4]={0},peak[4][4]={{0}},enemyPP[4]={0};
    for (u32 e=1;e<4;e+=2) {
        u32 lo,hi;
        if ((SGTacticalTrait(e,ABILITY_THICK_FAT) && (GetMoveType(attack)==TYPE_FIRE || GetMoveType(attack)==TYPE_ICE))
            || !SG273AttackRange(a,e,attack,&lo,&hi) || !lo) return 0;
        needs[e]=(gBattleMons[e].hp+lo-1)/lo;
        enum Type et[3];GetBattlerTypes(e,FALSE,et);enemyPP[e]=65535;
        bool32 known=FALSE;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(e,j)) {
            enum Move m=gBattleMons[e].moves[j];enum Type t=GetMoveType(m);u32 pw=GetMovePower(m);
            known=TRUE;enemyPP[e]=min(enemyPP[e],gBattleMons[e].pp[j]);
            if (!SG326Plain(e,m,FALSE) || GetMoveTarget(m)!=TARGET_SELECTED) return 0;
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
    u32 first=needs[f],rounds=first+needs[f^2];
    if (!first || !needs[f^2] || rounds>4 || app<rounds || enemyPP[f]<first || enemyPP[f^2]<rounds) return 0;
    /* Every foe can target either ally. Charge the entire finishing round.
     * For individual survival assume all hits target that individual;
     * for team HP use max of the two targets per single-target hit. */
    for (u32 v=0;v<4;v+=2)
        if (first*peak[f][v]+rounds*peak[f^2][v]>=gBattleMons[v].hp) return 0;
    u32 cost=first*max(peak[f][0],peak[f][2])+rounds*max(peak[f^2][0],peak[f^2][2]);
    if (cost>=gain) return 0;
    return 1+gain-cost;
}
'''
a='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest';assert s.count(a)==1;s=s.replace(a,'\n'+code+a)
# Make this distinct, fully safe opening opportunity available at the native
# pair selection boundary, before later rescue-only selectors can return.
# Gate the actual baseline as an ordinary attack; match real earlier receipt.
a='    if (forecast) SG134AllocateBlockedPartner(battler, info, r->unusableMask, &bestSlot, &bestTarget);'
b=r'''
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
                u32 score=SG329DewOpportunity(h,f,m,gBattleMons[h^2].pp[j]);
                if (score>bestDew) {bestDew=score;ds=mine;dt=mt;}
            }
        }
        if (bestDew) {bestSlot=ds;bestTarget=dt;goto sg137_selected;}
    }
'''
assert s.count(a)==1;s=s.replace(a,a+'\n'+b);o.write_text(s)
