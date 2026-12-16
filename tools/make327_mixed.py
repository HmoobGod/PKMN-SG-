from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='6d328dd9c76244da13307995ac8872d5388e01f32c9aa1ae78b9303c736242e9';assert not o.exists();s=raw.decode()
a=s.index('static bool32 SG326Scope(');b=s.index('static u32 SG326Redirect(',a)
scope=s[a:b].replace('SG326Scope','SG327MixedScope').replace('SG326Quiet','SG327MixedQuiet')
code=r'''
/* Separate mixed-threat redirection certificate: retain the immunity-only
 * selector unchanged. Both foes must be active; charge every eligible hit
 * to the helper on every projected round. No reflection or enemy chip credit. */
static bool32 SG327MixedQuiet(enum BattlerId b,enum BattlerId h,enum Ability t)
{
    if (SG326Quiet(b,h,t)) return TRUE;
    /* Run Away has no hit/order effect in trainer battles; Guts is
     * irrelevant to the clean-status special-only threat family. Thick Fat
     * is excluded from all credited Fire/Ice attack damage below. */
    return (b&1) && (t==ABILITY_RUN_AWAY || t==ABILITY_GUTS || t==ABILITY_THICK_FAT);
}
'''+scope+r'''
static u32 SG327MixedRedirect(enum BattlerId h,enum BattlerId f,enum Move attack,u32 app,u32 hpp)
{
    enum BattlerId a=h^2;
    if (SGDoubleLiveMask()!=15 || !SG326Plain(a,attack,FALSE)
        || !SG253Legal(h,MOVE_FOLLOW_ME) || GetMoveEffect(MOVE_FOLLOW_ME)!=EFFECT_FOLLOW_ME
        || GetBattlerMoveTargetType(h,MOVE_FOLLOW_ME)!=TARGET_USER || GetMovePriority(MOVE_FOLLOW_ME)<=0
        || IsPowderMove(MOVE_FOLLOW_ME)) return 0;
    enum Type ht[3],at[3];GetBattlerTypes(h,FALSE,ht);GetBattlerTypes(a,FALSE,at);
    bool32 immune=FALSE,exposed=FALSE;
    /* Necessary move-family gate before the detailed certificate. */
    for (u32 e=1;e<4;e+=2) for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(e,j)) {
        enum Move m=gBattleMons[e].moves[j];
        if (!SG326Plain(e,m,FALSE)) return 0;
        uq4_12_t mod=SGTacticalTypeModifier(GetMoveType(m),ht);
        if (mod>UQ_4_12(1.0)) return 0;
        if (mod) exposed=TRUE;else immune=TRUE;
    }
    if (!immune || !exposed || !SG327MixedScope(h)) return 0;
    for (u32 v=0;v<4;v+=2) for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(v,j)) {
        enum Move m=gBattleMons[v].moves[j];
        if (v==h && m==MOVE_FOLLOW_ME) continue;
        if (!SG326Plain(v,m,v==h)) return 0;
    }
    u32 rounds=0,first=0,oppPP=65535,pressure=0,peak[4]={0};
    for (u32 e=1;e<4;e+=2) {
        enum Type et[3];GetBattlerTypes(e,FALSE,et);
        u32 lo,hi;bool32 known=FALSE;
        if ((SGTacticalTrait(e,ABILITY_THICK_FAT) && (GetMoveType(attack)==TYPE_FIRE || GetMoveType(attack)==TYPE_ICE))
            || !SG273AttackRange(a,e,attack,&lo,&hi) || !lo) return 0;
        u32 need=(gBattleMons[e].hp+lo-1)/lo;rounds+=need;if (e==f) first=need;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(e,j)) {
            enum Move m=gBattleMons[e].moves[j];enum Type t=GetMoveType(m);u32 pw=GetMovePower(m);
            known=TRUE;oppPP=min(oppPP,gBattleMons[e].pp[j]);
            if (GetMoveTarget(m)!=TARGET_SELECTED || SGTacticalRedirectRisk(e,h,m) || SGTacticalRedirectRisk(e,a,m)
                || SGTacticalRecoveryEarly(h,e,MOVE_FOLLOW_ME,m)
                || SGTacticalTrait(e,ABILITY_STALWART) || SGTacticalTrait(e,ABILITY_PROPELLER_TAIL)
                || SGTacticalMovePower(e,a,m)!=pw || SGTacticalMovePower(e,h,m)!=pw) return 0;
            uq4_12_t mod=SGTacticalTypeModifier(t,ht);
            if (mod) {
                /* Upper rounding at every native damage multiplier, no
                 * favorable damage roll, absorption or reflected damage. */
                u32 atk=SGTacticalEnemyAttack(e,FALSE,SGTacticalStat(e,STAT_SPATK));
                u32 def=SGTacticalStat(h,STAT_SPDEF),power=SGTacticalEnemyPower(e,m,t,pw);
                if (!atk || !def || !power) return 0;
                u32 d=CalculateBaseDamage(power,atk,gBattleMons[e].level,def);
                d=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*d+1)/2:2*d;
                if (SGTacticalType(et,t)) d=(3*d+1)/2;
                d=(d*(u32)mod+4095)/4096+4;
                d=max(d,SG143DamageRollsMode(e,h,m,et,ht,pw,0,NULL,TRUE,FALSE).high+4);
                peak[e]=max(peak[e],d);
            } else if (SGTacticalEffectiveSpeed(e)>max(SGTacticalEffectiveSpeed(h),SGTacticalEffectiveSpeed(a))) {
                u32 low=min(SGTacticalDamageRange(e,a,m,et,at).low,
                    SG143DamageRollsMode(e,a,m,et,at,pw,0,NULL,FALSE,FALSE).low);
                if (low && 2*low>=gBattleMons[a].hp) pressure=max(pressure,low);
            }
        }
        if (!known) return 0;
    }
    if (!pressure || !first || rounds>4 || hpp<rounds || app<rounds || oppPP<rounds) return 0;
    u32 cost=rounds*(peak[1]+peak[3]);
    if (!cost || cost>=gBattleMons[h].hp || cost>=pressure) return 0;
    /* Prefer earlier removal of the damaging opponent, but the safety
     * budget above does not assume early removal. */
    return 10000-(rounds*100+first*10)+(peak[f]?1000:0);
}
'''
anchor='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest(enum BattlerId battler, u8 *slot, u8 *target)';assert s.count(anchor)==1;s=s.replace(anchor,'\n'+code+anchor)
anchor2='                u32 score=SG326Redirect(h,f,m,gBattleMons[h^2].pp[j],gBattleMons[h].pp[i]);\n                if (score>best) {best=score;bestSlot=mine;bestTarget=mt;}'
assert s.count(anchor2)==1
# Preserve every accepted immunity-only plan. Independent mixed family search only if none admitted.
block=r'''
        if (!best && SGDoubleLiveMask()==15) for (u32 h=0;h<4;h+=2) for (u32 i=0;i<MAX_MON_MOVES;i++) {
            if (gBattleMons[h].moves[i]!=MOVE_FOLLOW_ME || !SGTacticalMovePPAvailable(h,i)) continue;
            for (u32 j=0;j<MAX_MON_MOVES;j++) for (u32 f=1;f<4;f+=2) {
                enum Move m=gBattleMons[h^2].moves[j];u8 mine=battler==h?i:j,mt=battler==h?h:f;
                if (!SGTacticalMovePPAvailable(h^2,j) || (r->unusableMask&(1u<<mine)) || !info->currentPp[mine]
                    || (prior && (prior->move!=(battler==h?m:MOVE_FOLLOW_ME) || prior->target!=(battler==h?f:h)))) continue;
                u32 score=SG327MixedRedirect(h,f,m,gBattleMons[h^2].pp[j],gBattleMons[h].pp[i]);
                if (score>best) {best=score;bestSlot=mine;bestTarget=mt;}
            }
        }
'''
a=s.index(anchor2);z=s.index('\n    }\nsg137_selected:;',a);s=s[:z]+block+s[z:];o.write_text(s)
