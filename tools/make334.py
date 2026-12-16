from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='01c04914297de2e6321a98450b9df7eb08f128e98866681a81c8bfcdcfcc67eb';assert not o.exists();s=raw.decode()
# Distinct proof: one unavoidable early enemy attack and independent
# full-current single-target finish.
# The prior timely finishing proofs remain byte-for-byte unchanged.
anchor='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest';assert s.count(anchor)==1
code=r'''
/* Patch334: the fast ordinary enemy acts before either ally regardless of
 * their ordinary attack choice. Budget its full critical hit before healing.
 * Do not credit current chip, Force Return, future healing or favorable
 * targeting. Charge the full early hit to either ally's CURRENT HP.
 * No unverified multi-foe schedule is admitted. */
static u32 SG334EarlyPressure(enum BattlerId h,enum BattlerId f,enum Move attack)
{
    enum BattlerId a=h^2,w=f^2;
    if (!gBattleTurnCounter || SGDoubleLiveMask()!=(5|(1u<<f))
        || gAbsentBattlerFlags!=(1u<<w) || gBattleMons[w].hp
        || !SG326Plain(a,attack,FALSE) || gLastMoves[a]!=attack || gLastResultingMoves[a]!=attack
        || !SG253Legal(h,MOVE_LIFE_DEW) || GetMoveEffect(MOVE_LIFE_DEW)!=EFFECT_LIFE_DEW
        || GetMoveTarget(MOVE_LIFE_DEW)!=TARGET_USER || GetBattlerMoveTargetType(h,MOVE_LIFE_DEW)!=TARGET_USER
        || GetMovePriority(MOVE_LIFE_DEW)!=0 || GetMoveAdditionalEffectCount(MOVE_LIFE_DEW)
        || gBattleMons[h].volatiles.healBlock || gBattleMons[a].volatiles.healBlock
        || !SGDoubleScope(0) || !SGDoubleScope(2)
        || gChosenActionByBattler[0]==B_ACTION_SWITCH || gChosenActionByBattler[2]==B_ACTION_SWITCH
        || gBattleWeather || gFieldStatuses || gSideStatuses[0] || gSideStatuses[1]
        || B_AFFECTION_MECHANICS || (B_FLAG_INVERSE_BATTLE && FlagGet(B_FLAG_INVERSE_BATTLE))) return 0;
    u32 gain=0;
    for (u32 v=0;v<4;v+=2) {
        u32 hp=gBattleMons[v].hp,maxhp=gBattleMons[v].maxHP;
        if (!hp || !maxhp || hp>maxhp || gSpecialStatuses[v].distortedTypeMatchups) return 0;
        gain+=min(maxhp/4,maxhp-hp);
    }
    if (gain<min(gBattleMons[h].maxHP,gBattleMons[a].maxHP)/8
        || !SG331Scope(h) || !SG331EnemyScope() || !SGTacticalAllyHealSafe(h,a)
        || SGTacticalRecoveryEarly(h,a,MOVE_LIFE_DEW,attack)) return 0;
    for (u32 v=0;v<4;v+=2) for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(v,j)) {
        enum Move m=gBattleMons[v].moves[j];
        if (v==h && m==MOVE_LIFE_DEW) continue;
        if (!SG326Plain(v,m,v==h)) return 0;
    }
    /* Strict speed separation, no ties or uncertain timing. */
    if (SGTacticalEffectiveSpeed(f)<=max(SGTacticalEffectiveSpeed(h),SGTacticalEffectiveSpeed(a))) return 0;
    u32 peak[4]={0};
    {
        enum BattlerId e=f;
        u32 lo,hi;bool32 known=FALSE;
        if (gSpecialStatuses[e].distortedTypeMatchups
            || (SGTacticalTrait(e,ABILITY_THICK_FAT) && (GetMoveType(attack)==TYPE_FIRE || GetMoveType(attack)==TYPE_ICE))
            || !SG273AttackRange(a,e,attack,&lo,&hi) || lo<gBattleMons[e].hp) return 0;
        enum Type et[3];GetBattlerTypes(e,FALSE,et);
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(e,j)) {
            enum Move m=gBattleMons[e].moves[j];enum Type t=GetMoveType(m);u32 pw=GetMovePower(m);
            known=TRUE;
            if (!SG326Plain(e,m,FALSE) || GetMoveTarget(m)!=TARGET_SELECTED
                || !SGTacticalRecoveryEarly(h,e,MOVE_LIFE_DEW,m)
                || !SGTacticalRecoveryEarly(a,e,attack,m)) return 0;
            for (u32 v=0;v<4;v+=2) {
                if (SGTacticalRedirectRisk(e,v,m) || SGTacticalMovePower(e,v,m)!=pw) return 0;
                enum Type vt[3];GetBattlerTypes(v,FALSE,vt);
                uq4_12_t mod=SGTacticalTypeModifier(t,vt);
                /* No immunity/absorption credit in this damaging family. */
                if (!mod) return 0;
                u32 atk=SGTacticalEnemyAttack(e,FALSE,SGTacticalStat(e,STAT_SPATK));
                u32 def=SGTacticalStat(v,STAT_SPDEF),power=SGTacticalEnemyPower(e,m,t,pw);
                if (!atk || !def || !power) return 0;
                u32 d=CalculateBaseDamage(power,atk,gBattleMons[e].level,def);
                d=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*d+1)/2:2*d;
                if (SGTacticalType(et,t)) d=(3*d+1)/2;
                d=(d*(u32)mod+4095)/4096+4;
                d=max(d,SG143DamageRollsMode(e,v,m,et,vt,pw,0,NULL,TRUE,FALSE).high+4);
                peak[v]=max(peak[v],d);
            }
        }
        if (!known) return 0;
    }
    if (!peak[0] || !peak[2] || peak[0]>=gBattleMons[0].hp
        || peak[2]>=gBattleMons[2].hp) return 0;
    /* Both allies survive independently BEFORE healing. The unavoidable
     * early hit is not credited as added healing or reduced incoming damage. */
    return gain;
}
'''
s=s.replace(anchor,'\n'+code+anchor)
anchor='''        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
#endif
#if SG_RECONSTRUCTION_DOUBLE_NOTICE_ENABLED''';assert s.count(anchor)==1
new=r'''        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
    /* An early unavoidable hit does not preclude safe later recovery.
     * Existing support choices and exact partner receipts are authoritative. */
    if (gBattleTurnCounter && (forecast || prior) && (SGDoubleLiveMask()==7 || SGDoubleLiveMask()==13)
        && SG326Plain(battler,info->moves[bestSlot],TRUE))
    {
        u32 bestDew=0;u8 ds=bestSlot,dt=bestTarget;
        for (u32 h=0;h<4;h+=2) for (u32 i=0;i<MAX_MON_MOVES;i++) {
            if (gBattleMons[h].moves[i]!=MOVE_LIFE_DEW || !SGTacticalMovePPAvailable(h,i)) continue;
            for (u32 j=0;j<MAX_MON_MOVES;j++) for (u32 f=1;f<4;f+=2) {
                if (!IsBattlerAlive(f)) continue;
                enum Move m=gBattleMons[h^2].moves[j];u8 mine=battler==h?i:j,mt=battler==h?h:f;
                if (!SGTacticalMovePPAvailable(h^2,j) || (r->unusableMask&(1u<<mine)) || !info->currentPp[mine]
                    || (prior && (prior->move!=(battler==h?m:MOVE_LIFE_DEW) || prior->target!=(battler==h?f:h)))) continue;
                u32 score=SG334EarlyPressure(h,f,m);
                if (score>bestDew) {bestDew=score;ds=mine;dt=mt;}
            }
        }
        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
#endif
#if SG_RECONSTRUCTION_DOUBLE_NOTICE_ENABLED'''
s=s.replace(anchor,new);o.write_text(s)
