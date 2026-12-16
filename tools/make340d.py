"""Admit clean noncontact Grass 50% drain to shared attack rank; direct339."""
from pathlib import Path
import hashlib,sys
src,out=map(Path,sys.argv[1:]);raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()=='ceaeb039732302a410a5c419c9fb54e89d80a092c0a966da4ce9a97e94d29795';s=raw.decode()
k='static u32 SGTacticalRankWithPlanScores(enum BattlerId battler, enum BattlerId foe,'
assert s.count(k)==1;s=s.replace(k,'static bool32 SG340DrainAdmission(enum BattlerId h,enum BattlerId target,enum Move m);\n'+k)
k='if (GetMoveEffect(move) != EFFECT_HIT && !fakeOut) continue;';assert s.count(k)==1
s=s.replace(k,'if (GetMoveEffect(move) != EFFECT_HIT && !fakeOut\n            && (single || GetMoveEffect(move)!=EFFECT_ABSORB || !SG340DrainAdmission(battler,foe,move))) continue;')
k='static bool32 SG331ScopeMode(enum BattlerId h,u32 scopeMode)';assert s.count(k)==1
s=s.replace(k,'''/* No status/weather/switching interaction for these actor-only traits. */
static bool32 SG340DrainQuiet(enum BattlerId b,enum BattlerId h,enum Ability t)
{
    return b==h && (t==ABILITY_LEAF_GUARD || t==ABILITY_NATURAL_CURE);
}
'''+k)
for t in ('gBattleMons[b].ability','gBattleMons[b].innates[j]'):
 k=f'!(scopeMode==6 && SG339Quiet(b,h,{t}))';assert s.count(k)==1;s=s.replace(k,k+f' && !(scopeMode==7 && SG340DrainQuiet(b,h,{t}))')
k='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest';assert s.count(k)==1
s=s.replace(k,'''\n/* Admission, not an override. Same ordinary damage scoring and joint
 * ranker; no healing credit in survival or favorable target prediction.
 * A same-category ordinary alternative remains available for cleanup. */
static bool32 SG340DrainAdmission(enum BattlerId h,enum BattlerId target,enum Move m)
{
    if (!IsOnPlayerSide(h) || IsOnPlayerSide(target) || SGDoubleLiveMask()!=15
        || gAbsentBattlerFlags || GetMoveEffect(m)!=EFFECT_ABSORB || !IsBattleMoveSpecial(m)
        || GetMoveType(m)!=TYPE_GRASS || GetMoveAbsorbPercentage(m)!=50
        || GetMoveTarget(m)!=TARGET_SELECTED || GetBattlerMoveTargetType(h,m)!=TARGET_SELECTED
        || GetMovePriority(m)!=0 || GetMoveAccuracy(m)!=100 || !GetMovePower(m)
        || MoveMakesContact(m) || IsSoundMove(m) || IsWindMove(m) || IsSlicingMove(m)
        || GetMoveStrikeCount(m)>1 || GetMoveAdditionalEffectCount(m)
        || MoveIgnoresTargetAbility(m) || MoveIgnoresTypeIfFlyingAndUngrounded(m) || MoveIgnoresProtect(m)
        || IsZMove(m) || IsMaxMove(m) || !SG133StableActiveType(h,m)
        || gBattleMons[h].hp>=gBattleMons[h].maxHP || IsHealBlockPreventingMove(h,m)
        || !SG253Legal(h,m) || !SG331ScopeMode(h,7) || !SG331EnemyScope()) return FALSE;
    enum BattlerId a=h^2;
    enum Type ht[3],at[3];GetBattlerTypes(h,FALSE,ht);GetBattlerTypes(a,FALSE,at);
    u32 peak[4]={0};
    for (u32 e=1;e<4;e+=2) {
        enum Type et[3];GetBattlerTypes(e,FALSE,et);
        if (gSpecialStatuses[e].distortedTypeMatchups || SGTacticalTrait(e,ABILITY_LIQUID_OOZE)
            || SGTacticalTrait(e,ABILITY_SAP_SIPPER) || SG132AdditionalBlock(e,m)
            || SGTacticalRedirectRisk(h,e,m) || SGTacticalChargeExposure(h,e,m)
            || !SGTacticalReachable(h,e,m) || SG143Accuracy(h,e,m)!=100 || SGTacticalAccuracy(h,e,m)!=100
            || SGTacticalAttackCost(h,e,m,gBattleMons[e].hp) || !SG274BeforeFoe(h,e,m)
            || SGTacticalMovePower(h,e,m)!=GetMovePower(m)) return FALSE;
        struct SGTacticalRange drain=SGTacticalDamageRange(h,e,m,ht,et);
        u32 off=SGTacticalStat(h,STAT_SPATK),def=SGTacticalStat(e,STAT_SPDEF);
        if (!off || !def || !drain.low) return FALSE;
        u32 low=CalculateBaseDamage(GetMovePower(m),off,gBattleMons[h].level,def)*DMG_ROLL_PERCENT_LO/100;
        if (SGTacticalType(ht,GetMoveType(m))) low=low*3/2;
        low=low*(u32)SGTacticalTypeModifier(GetMoveType(m),et)/4096;
        low=low>2?low-2:0;
        low=min(low,drain.low);
        if (e==target && min(gBattleMons[h].maxHP-gBattleMons[h].hp,min(low,gBattleMons[e].hp)/2)<gBattleMons[h].maxHP/16) return FALSE;
        bool32 ordinary=FALSE,partner=FALSE;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(h,j)) {
            enum Move o=gBattleMons[h].moves[j];if (o==m) continue;
            u32 l,u;
            if (!SG326Plain(h,o,FALSE) || GetMoveType(o)!=GetMoveType(m)
                || !SG273AttackRange(h,e,o,&l,&u) || !SG274BeforeFoe(h,e,o)
                || low<u || gBattleMons[h].pp[j]<2) return FALSE;
            ordinary=TRUE;
        }
        /* Every live PP-backed partner option must be ordinary and safe.
         * No assumed selection. No preemption of the draining target by
         * a partner crit; use full, not spread-discounted, critical bound. */
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(a,j)) {
            enum Move o=gBattleMons[a].moves[j];u32 pw=GetMovePower(o);
            if (!SG326Plain(a,o,TRUE) || !SG253Legal(a,o) || !pw
                || gBattleMons[a].pp[j]<2 || SGTacticalMovePower(a,e,o)!=pw
                || !SGTacticalReachable(a,e,o) || SGTacticalRedirectRisk(a,e,o)
                || SGTacticalAttackCost(a,e,o,gBattleMons[e].hp) || SG132AdditionalBlock(e,o)
                || SG143Accuracy(a,e,o)!=100 || SGTacticalAccuracy(a,e,o)!=100) return FALSE;
            if (!SGTacticalTypeModifier(GetMoveType(o),et)) return FALSE;
            u32 d=CalculateBaseDamage(pw,SGTacticalStat(a,STAT_SPATK),gBattleMons[a].level,def);
            d=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*d+1)/2:2*d;
            if (SGTacticalType(at,GetMoveType(o))) d=(3*d+1)/2;
            d=(d*(u32)SGTacticalTypeModifier(GetMoveType(o),et)+4095)/4096+4;
            if (d>=gBattleMons[e].hp || !SGTacticalDamageRange(a,e,o,at,et).low) return FALSE;
            partner=TRUE;
        }
        if (!ordinary || !partner) return FALSE;
        for (u32 v=0;v<4;v+=2) {
            if (gSpecialStatuses[v].distortedTypeMatchups) return FALSE;
            enum Type vt[3];GetBattlerTypes(v,FALSE,vt);u32 worst=0;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(e,j)) {
                enum Move o=gBattleMons[e].moves[j];enum Type t=GetMoveType(o);u32 pw=GetMovePower(o);
                if (!SG326Plain(e,o,FALSE) || IsWindMove(o) || IsSlicingMove(o)
                    || GetMoveAccuracy(o)!=100 || SGTacticalMovePower(e,v,o)!=pw) return FALSE;
                u32 atk=SGTacticalEnemyAttack(e,FALSE,gBattleMons[e].spAttack),df=SGTacticalStat(v,STAT_SPDEF),power=SGTacticalEnemyPower(e,o,t,pw);
                uq4_12_t mod=SGTacticalTypeModifier(t,vt);if (!atk || !df || !power || !mod) return FALSE;
                u32 d=CalculateBaseDamage(power,atk,gBattleMons[e].level,df);
                d=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*d+1)/2:2*d;
                if (SGTacticalType(et,t)) d=(3*d+1)/2;
                d=(d*(u32)mod+4095)/4096+4;
                worst=max(worst,max(d,SG143DamageRollsMode(e,v,o,et,vt,pw,0,NULL,TRUE,FALSE).high+4));
            }
            if (!worst) return FALSE;
            peak[v]+=worst;
        }
    }
    return peak[0]<gBattleMons[0].hp && peak[2]<gBattleMons[2].hp;
}
'''+k)
out.write_text(s)
