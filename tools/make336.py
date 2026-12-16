from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='1c369f4becf8f5dee7e7e5d6ece41c8c0b74d1e767576730d33f7c65cbb7a18e';assert not o.exists();s=raw.decode()
# Mode 3 only: actual observed enemy SpA drops and explicit quiet Ice Scales.
start=s.index('static bool32 SG331ScopeMode(');end=s.index('\nstatic bool32 SG331Scope(',start)
old=s[start:end];scope=old.replace('scopeMode==2 &&','(scopeMode==2 || scopeMode==3) &&')
a='if (gBattleMons[b].statStages[j]!=DEFAULT_STAT_STAGE) return FALSE;'
b='if (gBattleMons[b].statStages[j]!=DEFAULT_STAT_STAGE && !(scopeMode==3 && (b&1) && j==STAT_SPATK && gBattleMons[b].statStages[j]<DEFAULT_STAT_STAGE)) return FALSE;'
assert scope.count(a)==1;scope=scope.replace(a,b);s=s[:start]+scope+s[end:]
anchor='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest';assert s.count(anchor)==1
code=r'''
/* Patch336: distribute actual damaging special-offense drops across two
 * persistent live threats. Do not change the move, force a partner move,
 * assume a future knockout, or substitute for an earlier certified pair.
 * Every modeled current hit (including criticals which ignore drops) must
 * be independently survivable by either ally under full focus. */
static bool32 SG336BalancedDrop(enum BattlerId h,enum BattlerId old,enum Move drop,const struct SGTacticalPlan *prior)
{
    enum BattlerId a=h^2,alt=old^2;
    if (!gBattleTurnCounter || SGDoubleLiveMask()!=15 || gAbsentBattlerFlags || !(old&1)
        || gBattleMons[old].statStages[STAT_SPATK]>=DEFAULT_STAT_STAGE
        || gBattleMons[alt].statStages[STAT_SPATK]<=gBattleMons[old].statStages[STAT_SPATK]
        || gLastMoves[h]!=drop || gLastResultingMoves[h]!=drop
        || !IsBattleMoveSpecial(drop) || MoveMakesContact(drop) || IsSoundMove(drop)
        || !SG133StableActiveType(h,drop) || GetMoveType(drop)==TYPE_FAIRY
        || MoveIgnoresTypeIfFlyingAndUngrounded(drop) || MoveIgnoresProtect(drop)
        || GetMoveTarget(drop)!=TARGET_SELECTED || !SG331ScopeMode(h,3) || !SG331EnemyScope()) return FALSE;
    u32 benefit[4][4]={{0}},crit[4]={0};
    for (u32 e=1;e<4;e+=2) {
        u32 hi;int atk,spa;
        if (gSpecialStatuses[e].distortedTypeMatchups || !SG288DropRange(h,e,drop,&hi,&atk,&spa)
            || atk || spa!=1 || !SG274BeforeFoe(h,e,drop)) return FALSE;
        /* No alternative immediate KO even on a critical. Treat all owned
         * attacks as if they could target this foe together, including a
         * spread attack; ignore defensive reductions in the upper bound. */
        u32 own[4]={0};
        for (u32 b=0;b<4;b+=2) {
            bool32 available=FALSE;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(b,j)) {
                enum Move m=gBattleMons[b].moves[j];
                if (b==a && prior && m!=prior->move) continue;
                bool32 debuff=b==h && m==drop;
                bool32 pixilate=b==h && GetMoveType(m)==TYPE_NORMAL && SGTacticalTrait(b,ABILITY_PIXILATE)
                    && SG326Plain(b,m,TRUE) && !SG133StableActiveType(b,m);
                if (!SG253Legal(b,m) || (!debuff && !pixilate && !SG326Plain(b,m,FALSE) && !SG331PlainSpread(b,m))
                    || (!pixilate && !SG133StableActiveType(b,m)) || GetMoveType(m)==TYPE_FAIRY
                    || SGTacticalAttackCost(b,e,m,gBattleMons[e].hp) || SG132AdditionalBlock(e,m)) return FALSE;
                if (b==a && !SG331PlainSpread(b,m)) return FALSE; /* preserve spread progress */
                enum Type bt[3],et[3];GetBattlerTypes(b,FALSE,bt);GetBattlerTypes(e,FALSE,et);
                u32 pw=SGTacticalMovePower(b,e,m),off=SGTacticalStat(b,STAT_SPATK),def=SGTacticalStat(e,STAT_SPDEF);
                if (!pw || pw!=GetMovePower(m) || !off || !def) return FALSE;
                u32 d=CalculateBaseDamage(pw,off,gBattleMons[b].level,def);
                d=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*d+1)/2:2*d;
                enum Type t=GetMoveType(m);
                u32 norm=d;
                if (SGTacticalType(bt,t)) norm=(3*norm+1)/2;
                norm=(norm*(u32)SGTacticalTypeModifier(t,et)+4095)/4096+4;
                norm=max(norm,SG143DamageRollsMode(b,e,m,bt,et,pw,0,NULL,TRUE,FALSE).high+4);
                if (debuff) norm=max(norm,hi);
                /* The native clean-scope modifiers below apply to every
                 * eligible hit. Upper bounds round up; account for conversion
                 * and both possible native boosts before Ice Scales. */
                if (SGTacticalTrait(e,ABILITY_THICK_FAT) && (t==TYPE_FIRE || t==TYPE_ICE)) norm=(norm+1)/2+2;
                if (SGTacticalTrait(e,ABILITY_ICE_SCALES)) norm=(norm+1)/2+2;
                if (pixilate) {
                    u32 fairy=d;
                    if (SGTacticalType(bt,TYPE_FAIRY)) fairy=(3*fairy+1)/2;
                    fairy=(fairy*(u32)SGTacticalTypeModifier(TYPE_FAIRY,et)+4095)/4096;
                    /* Upper bound native 1.2/1.3 Ate and 1.33 aura, even
                     * if the boost is not actually enabled this turn. */
                    fairy=(fairy*13+9)/10;fairy=(fairy*134+99)/100+8;
                    if (SGTacticalTrait(e,ABILITY_ICE_SCALES)) fairy=(fairy+1)/2+2;
                    norm=max(norm,fairy);
                }
                own[b]=max(own[b],norm);available=TRUE;
            }
            if (!available) return FALSE;
        }
        if (own[0]+own[2]>=gBattleMons[e].hp) return FALSE;
        enum Type et[3];GetBattlerTypes(e,FALSE,et);
        for (u32 v=0;v<4;v+=2) {
            if (gSpecialStatuses[v].distortedTypeMatchups) return FALSE;
            enum Type vt[3];GetBattlerTypes(v,FALSE,vt);
            u32 minGain=65535,maxGain=0,peak=0;bool32 known=FALSE;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(e,j)) {
                enum Move m=gBattleMons[e].moves[j];enum Type t=GetMoveType(m);u32 pw=GetMovePower(m);known=TRUE;
                if (!SG326Plain(e,m,FALSE) || GetMoveTarget(m)!=TARGET_SELECTED || !SG274BeforeFoe(h,e,drop)
                    || SGTacticalRecoveryEarly(h,e,drop,m) || SGTacticalRedirectRisk(e,v,m)
                    || SGTacticalMovePower(e,v,m)!=pw || MoveAlwaysCrits(m)) return FALSE;
                uq4_12_t mod=SGTacticalTypeModifier(t,vt);
                u32 def=SGTacticalStat(v,STAT_SPDEF),power=SGTacticalEnemyPower(e,m,t,pw);
                u32 atk=SGTacticalEnemyAttack(e,FALSE,gBattleMons[e].spAttack);
                if (!mod || !def || !power || !atk) return FALSE;
                u32 d=CalculateBaseDamage(power,atk,gBattleMons[e].level,def);
                d=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*d+1)/2:2*d;
                if (SGTacticalType(et,t)) d=(3*d+1)/2;
                d=(d*(u32)mod+4095)/4096+4;
                peak=max(peak,max(d,SG143DamageRollsMode(e,v,m,et,vt,pw,0,NULL,TRUE,FALSE).high+4));
                u32 lowered=SGTacticalLoweredOffense(e,STAT_SPATK,1);
                if (!lowered) return FALSE;
                struct SGTacticalRange before=SG143DamageRollsMode(e,v,m,et,vt,pw,0,NULL,FALSE,FALSE);
                struct SGTacticalRange after=SG143DamageRollsMode(e,v,m,et,vt,pw,lowered,NULL,FALSE,FALSE);
                /* Compare matched damage-roll endpoints. Do not treat
                 * normal mitigation as critical-hit protection. */
                u32 lo=before.low>after.low+2?before.low-after.low-2:0;
                u32 up=before.high>after.high?before.high-after.high+2:2;
                minGain=min(minGain,lo);maxGain=max(maxGain,up);
            }
            if (!known || !peak) return FALSE;
            crit[v]+=peak;benefit[e][v]=e==alt?minGain:maxGain;
        }
    }
    u32 improved=0;
    for (u32 v=0;v<4;v+=2) {
        if (!gBattleMons[v].hp || crit[v]>=gBattleMons[v].hp || benefit[alt][v]<=benefit[old][v]) return FALSE;
        improved+=benefit[alt][v]-benefit[old][v];
    }
    return improved>=8;
}
'''
s=s.replace(anchor,'\n'+code+anchor)
a='sg137_selected:;';assert s.count(a)==1
b='''    if (!screenFound && !sg293EarlierDrop && (forecast || prior) && SGDoubleLiveMask()==15
        && SG336BalancedDrop(battler,bestTarget,info->moves[bestSlot],prior))
        bestTarget^=2;
sg137_selected:;'''
s=s.replace(a,b);o.write_text(s)
