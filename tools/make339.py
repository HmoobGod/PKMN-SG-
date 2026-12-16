from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='b54f026728e7e1a4bc00ba0622171d68388e40a354a837c8801028e29a29a504';assert not o.exists();s=raw.decode()
# Separate clean status-drop scope. No earlier move admission changes.
a=s.index('static bool32 SG331ScopeMode(');b=s.index('\nstatic bool32 SG331Scope(',a);code=s[a:b]
for expr in ('gBattleMons[b].ability','gBattleMons[b].innates[j]'):
 x='!SG331Quiet(b,h,'+expr+')';assert code.count(x)==1
 code=code.replace(x,x+' && !(scopeMode==6 && SG339Quiet(b,h,'+expr+'))')
s=s[:a]+'''/* Noncontact ordinary hits, no status beyond Attack drop, no field.
 * Rough Skin/Long Reach cannot matter; no slicing, weather, trapping
 * or switching. Scrappy is not credited to damage. */
static bool32 SG339Quiet(enum BattlerId b,enum BattlerId h,enum Ability t)
{
    if (b==h && (t==ABILITY_RUN_AWAY || t==ABILITY_SCRAPPY)) return TRUE;
    return (b&1) && (t==ABILITY_ROUGH_SKIN || t==ABILITY_LONG_REACH
        || t==ABILITY_OVERCOAT || t==ABILITY_SHARPNESS);
}
'''+code+s[b:]
a='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest';assert s.count(a)==1
code=r'''
/* Patch339: opening noncontact Attack mitigation. No future drop credit
 * in survival, no available immediate KO sacrificed, partner progress
 * independently bounded. Do not repeat a zero-damage move indefinitely. */
static bool32 SG339Growl(enum BattlerId h, const struct SGTacticalPlan *prior)
{
    enum BattlerId a=h^2,anchor=GetOpposingSideBattler(h),pa=GetOpposingSideBattler(a);
    if (gBattleTurnCounter || SGDoubleLiveMask()!=15 || gAbsentBattlerFlags
        || !SG331ScopeMode(h,6) || !SG253Legal(h,MOVE_GROWL)
        || GetMoveEffect(MOVE_GROWL)!=EFFECT_ATTACK_DOWN || !IsBattleMoveStatus(MOVE_GROWL)
        || GetMoveTarget(MOVE_GROWL)!=TARGET_BOTH || GetBattlerMoveTargetType(h,MOVE_GROWL)!=TARGET_BOTH
        || GetMoveAccuracy(MOVE_GROWL)!=100 || GetMovePriority(MOVE_GROWL)!=0
        || MoveMakesContact(MOVE_GROWL) || !IsSoundMove(MOVE_GROWL)
        || !IsBattlerAlive(anchor) || !IsBattlerAlive(pa)) return FALSE;
    u32 peak[4]={0},gain[4]={0};
    for (u32 e=1;e<4;e+=2) {
        enum Type et[3];GetBattlerTypes(e,FALSE,et);
        struct SGTacticalDropImpact impact={0};
        if (gSpecialStatuses[e].distortedTypeMatchups || SGTacticalStatusBlocked(e,MOVE_GROWL,et)
            || SGTacticalTrait(e,ABILITY_HYPER_CUTTER) || SGTacticalTrait(e,ABILITY_SOUNDPROOF)
            || SGTacticalTrait(e,ABILITY_GUARD_DOG) || SGTacticalRedirectRisk(h,e,MOVE_GROWL)
            || !SGTacticalReachable(h,e,MOVE_GROWL) || !SG274BeforeFoe(h,e,MOVE_GROWL)
            || SG143Accuracy(h,e,MOVE_GROWL)!=100 || SGTacticalAccuracy(h,e,MOVE_GROWL)!=100
            || !SG167DropImpactMode(h,e,MOVE_GROWL,&impact,1,0)) return FALSE;
        /* Account for every PP-backed ally attack, not just the expected
         * selection. A possible combined immediate KO keeps priority. */
        u32 own[4]={0},low[4]={0},reflection=0;
        for (u32 v=0;v<4;v+=2) {
            if (gSpecialStatuses[v].distortedTypeMatchups) return FALSE;
            enum Type vt[3];GetBattlerTypes(v,FALSE,vt);bool32 seen=FALSE;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(v,j)) {
                enum Move m=gBattleMons[v].moves[j];
                if (v==h && m==MOVE_GROWL) continue;
                u32 lo=SG331SpreadLow(v,e,m);
                if (!SG331PlainSpread(v,m) || GetMoveType(m)==TYPE_FAIRY || !SG253Legal(v,m)
                    || !lo || gBattleMons[v].pp[j]<4 || SGTacticalType(et,TYPE_GHOST)) return FALSE;
                low[v]=low[v]?min(low[v],lo):lo;
                if (v==a && prior && (prior->move!=m || prior->target!=pa)) return FALSE;
                u32 pw=GetMovePower(m),off=SGTacticalStat(v,STAT_SPATK),def=SGTacticalStat(e,STAT_SPDEF);
                if (!pw || !off || !def) return FALSE;
                u32 d=CalculateBaseDamage(pw,off,gBattleMons[v].level,def);
                /* Both opponents begin alive. If the sum of both rounded-up
                 * spread critical bounds PLUS potential native reflected
                 * damage is below each current HP, neither can disappear
                 * before either spread attack; hence the spread factor is
                 * valid for both. Do not credit reflection as progress. */
                d=(d*(u32)SGTacticalSpread(v,e,m)+4095)/4096+1;
                d=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*d+1)/2:2*d;
                enum Type t=GetMoveType(m);if (SGTacticalType(vt,t)) d=(3*d+1)/2;
                d=(d*(u32)SGTacticalTypeModifier(t,et)+4095)/4096+4;
                d=max(d,SG143DamageRollsMode(v,e,m,vt,et,pw,0,NULL,TRUE,FALSE).high+4);
                own[v]=max(own[v],d);seen=TRUE;

            }
            if (!seen) return FALSE;
            u32 worst=0;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(e,j)) {
                enum Move m=gBattleMons[e].moves[j];enum Type t=GetMoveType(m);u32 pw=GetMovePower(m);
                if (!IsBattleMovePhysical(m) || GetMoveEffect(m)!=EFFECT_HIT || GetMoveTarget(m)!=TARGET_SELECTED
                    || GetBattlerMoveTargetType(e,m)!=TARGET_SELECTED || GetMovePriority(m)!=0
                    || MoveMakesContact(m) || IsSoundMove(m) || IsSlicingMove(m) || GetMoveStrikeCount(m)>1
                    || GetMoveAdditionalEffectCount(m) || MoveIgnoresTargetAbility(m)
                    || MoveIgnoresTypeIfFlyingAndUngrounded(m) || MoveIgnoresProtect(m)
                    || IsZMove(m) || IsMaxMove(m) || !SG133StableActiveType(e,m) || t==TYPE_FAIRY
                    || !pw || GetMoveAccuracy(m)!=100 || SGTacticalRedirectRisk(e,v,m)
                    || SGTacticalMovePower(e,v,m)!=pw || SGTacticalRecoveryEarly(h,e,MOVE_GROWL,m)) return FALSE;
                u32 off=SGTacticalEnemyAttack(e,TRUE,gBattleMons[e].attack),def=SGTacticalStat(v,STAT_DEF),power=SGTacticalEnemyPower(e,m,t,pw);
                uq4_12_t mod=SGTacticalTypeModifier(t,vt);if (!off || !def || !power || !mod) return FALSE;
                u32 d=CalculateBaseDamage(power,off,gBattleMons[e].level,def);
                d=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*d+1)/2:2*d;
                if (SGTacticalType(et,t)) d=(3*d+1)/2;
                d=(d*(u32)mod+4095)/4096+4;
                worst=max(worst,max(d,SG143DamageRollsMode(e,v,m,et,vt,pw,0,NULL,TRUE,FALSE).high+4));
            }
            if (!worst || impact.before[v/2]<=impact.after[v/2]) return FALSE;
            peak[v]+=worst;gain[v]+=impact.before[v/2]-impact.after[v/2];
            if (SGTacticalTrait(v,ABILITY_FORCE_RETURN)) reflection=max(reflection,(worst*30+99)/100+1);
        }
        if (own[0]+own[2]+reflection>=gBattleMons[e].hp) return FALSE;
        /* One current partner attack plus three future joint attack rounds
         * is a legal full-current damage horizon, not an action prediction.
         * No credit for the expected stat drop, reflected chip or favorable
         * target choices. Growl is opening-only; do not repeatedly stall. */
        if (low[a]+3*(low[0]+low[2])<gBattleMons[e].hp) return FALSE;
    }
    return peak[0]<gBattleMons[0].hp && peak[2]<gBattleMons[2].hp
        && gain[0]>=gBattleMons[0].maxHP/16 && gain[2]>=gBattleMons[2].maxHP/16;
}
'''
s=s.replace(a,'\n'+code+a)
a='sg137_selected:;';assert s.count(a)==1
s=s.replace(a,'''    if (!screenFound && !sg293EarlierDrop && (forecast || prior)
        && SG331PlainSpread(battler,info->moves[bestSlot]))
        for (u32 i=0;i<MAX_MON_MOVES;i++) if (info->moves[i]==MOVE_GROWL
            && !(r->unusableMask&(1u<<i)) && info->currentPp[i] && SG339Growl(battler,prior))
        {bestSlot=i;bestTarget=GetOpposingSideBattler(battler);break;}
sg137_selected:;''')
o.write_text(s)
