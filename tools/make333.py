from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='0f541c3a1020f80928d61ea039ac526b82dcd6e6b144ae631a2b82035460ab42';assert not o.exists();s=raw.decode()
# Share the existing scope without changing any earlier admission or proof.
start=s.index('static bool32 SG331Scope(enum BattlerId h)');end=s.index('\nstatic bool32 SG331PlainSpread',start)
orig=s[start:end];scope=orig.replace('static bool32 SG331Scope(enum BattlerId h)','static bool32 SG331ScopeMode(enum BattlerId h,bool32 immunityPlan)')
for expr in ('gBattleMons[b].ability','gBattleMons[b].innates[j]'):
 old='!SG331Quiet(b,h,'+expr+')';new='(!SG331Quiet(b,h,'+expr+') && !(immunityPlan && (b&1) && SG333Quiet('+expr+')))';assert scope.count(old)==1;scope=scope.replace(old,new)
s=s[:start]+'''/* Contextual enemy-only traits for the new clean immunity proof. Native
 * Merciless requires poison; Limber requires paralysis. No contact, status
 * or secondary effects can introduce either condition in this scope. */
static bool32 SG333Quiet(enum Ability t)
{
    return t==ABILITY_MERCILESS || t==ABILITY_LIMBER;
}
'''+scope+'''\nstatic bool32 SG331Scope(enum BattlerId h)
{
    return SG331ScopeMode(h,FALSE);
}
'''+s[end:]
anchor='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest';assert s.count(anchor)==1
code=r'''
/* Patch333: current damaging threat must fall before any enemy attack.
 * A second live foe may remain only if EVERY PP-backed ordinary attack
 * is naturally type-immune against BOTH allies. Bound cleanup using its
 * FULL current HP and the pessimistic two-target damage floor, with no
 * credit for chip on this turn or for future favorable target choices.
 * Reserve one attack/immune PP turn now plus the entire cleanup horizon.
 * No speculative two-hit damage sum, reflection, or hidden action reads. */
static u32 SG333ImmuneDew(enum BattlerId h,enum Move attack,u32 app)
{
    enum BattlerId a=h^2;
    if (!gBattleTurnCounter || SGDoubleLiveMask()!=15 || gAbsentBattlerFlags
        || app<2 || !SG331PlainSpread(a,attack) || gLastMoves[a]!=attack || gLastResultingMoves[a]!=attack
        || !SG253Legal(h,MOVE_LIFE_DEW) || GetMoveEffect(MOVE_LIFE_DEW)!=EFFECT_LIFE_DEW
        || GetMoveTarget(MOVE_LIFE_DEW)!=TARGET_USER || GetBattlerMoveTargetType(h,MOVE_LIFE_DEW)!=TARGET_USER
        || GetMovePriority(MOVE_LIFE_DEW)!=0 || GetMoveAdditionalEffectCount(MOVE_LIFE_DEW)
        || gBattleMons[h].volatiles.healBlock || gBattleMons[a].volatiles.healBlock) return 0;
    u32 gain=0;
    for (u32 v=0;v<4;v+=2) {
        u32 hp=gBattleMons[v].hp,maxhp=gBattleMons[v].maxHP;
        if (!hp || !maxhp || hp>maxhp) return 0;
        gain+=min(maxhp/4,maxhp-hp);
    }
    if (gain<min(gBattleMons[h].maxHP,gBattleMons[a].maxHP)/8
        || !SG331ScopeMode(h,TRUE) || !SG331EnemyScope() || !SGTacticalAllyHealSafe(h,a)
        || SGTacticalRecoveryEarly(h,a,MOVE_LIFE_DEW,attack)) return 0;
    for (u32 v=0;v<4;v+=2) for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(v,j)) {
        enum Move m=gBattleMons[v].moves[j];
        if (v==h && m==MOVE_LIFE_DEW) continue;
        if (!SG326Plain(v,m,TRUE) && !SG331PlainSpread(v,m)) return 0;
    }
    u32 liveThreats=0,immuneFoe=0,horizon=0,immunePP=65535;
    enum Type ht[3],at[3];GetBattlerTypes(h,FALSE,ht);GetBattlerTypes(a,FALSE,at);
    for (u32 e=1;e<4;e+=2) {
        u32 low=SG331SpreadLow(a,e,attack);bool32 damaging=FALSE,known=FALSE;u32 pp=65535;
        if (!low || !SG274BeforeFoe(a,e,attack)) return 0;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(e,j)) {
            enum Move m=gBattleMons[e].moves[j];enum Type t=GetMoveType(m);known=TRUE;
            if (!SG326Plain(e,m,FALSE) || GetMoveTarget(m)!=TARGET_SELECTED
                || SGTacticalRecoveryEarly(h,e,MOVE_LIFE_DEW,m) || SGTacticalRedirectRisk(e,h,m)
                || SGTacticalRedirectRisk(e,a,m) || SGTacticalMovePower(e,h,m)!=GetMovePower(m)
                || SGTacticalMovePower(e,a,m)!=GetMovePower(m)) return 0;
            /* Only the native Dragon/Fairy immunity is verified here. Distortion
             * can replace even a zero type multiplier with a nonzero value. */
            if (t!=TYPE_DRAGON || SGTacticalTypeModifier(t,ht) || SGTacticalTypeModifier(t,at)
                || gSpecialStatuses[h].distortedTypeMatchups || gSpecialStatuses[a].distortedTypeMatchups) damaging=TRUE;
            pp=min(pp,gBattleMons[e].pp[j]);
        }
        if (!known) return 0;
        if (damaging) {
            if (low<gBattleMons[e].hp) return 0;
            liveThreats++;
        } else {
            /* Leave the old both-KO proof untouched; the new case needs
             * a live, non-finishing, truly immune-to-both threat slot. */
            if (low>=gBattleMons[e].hp) return 0;
            immuneFoe++;horizon=1+(gBattleMons[e].hp+low-1)/low;immunePP=pp;
        }
    }
    return liveThreats==1 && immuneFoe==1 && horizon<=4 && app>=horizon && immunePP>=horizon ? gain:0;
}
'''
s=s.replace(anchor,'\n'+code+anchor)
anchor='''        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
#endif
#if SG_RECONSTRUCTION_DOUBLE_NOTICE_ENABLED''';assert s.count(anchor)==1
new=r'''        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
    /* Midbattle immunity-protected recovery, only ordinary selections.
     * Existing support and exact partner receipt remain authoritative. */
    if (gBattleTurnCounter && SGDoubleLiveMask()==15 && !gAbsentBattlerFlags
        && (forecast || prior) && (SG326Plain(battler,info->moves[bestSlot],TRUE)
            || SG331PlainSpread(battler,info->moves[bestSlot])))
    {
        u32 bestDew=0;u8 ds=bestSlot,dt=bestTarget;
        for (u32 h=0;h<4;h+=2) for (u32 i=0;i<MAX_MON_MOVES;i++) {
            if (gBattleMons[h].moves[i]!=MOVE_LIFE_DEW || !SGTacticalMovePPAvailable(h,i)) continue;
            enum BattlerId anchor=GetOpposingSideBattler(h^2);
            for (u32 j=0;j<MAX_MON_MOVES;j++) {
                enum Move m=gBattleMons[h^2].moves[j];u8 mine=battler==h?i:j,mt=battler==h?h:anchor;
                if (!SG331PlainSpread(h^2,m) || !SGTacticalMovePPAvailable(h^2,j)
                    || (r->unusableMask&(1u<<mine)) || !info->currentPp[mine]
                    || (prior && (prior->move!=(battler==h?m:MOVE_LIFE_DEW) || prior->target!=(battler==h?anchor:h)))) continue;
                u32 score=SG333ImmuneDew(h,m,gBattleMons[h^2].pp[j]);
                if (score>bestDew) {bestDew=score;ds=mine;dt=mt;}
            }
        }
        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
#endif
#if SG_RECONSTRUCTION_DOUBLE_NOTICE_ENABLED'''
s=s.replace(anchor,new);o.write_text(s)
