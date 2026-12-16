from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='aa1afe41d83fc19d863523bdc33a7620988c38ff356eba67aaa0a0980c109f29';assert not o.exists();s=raw.decode()
# A new scope mode allows ONLY enemy Ice Scales, explicitly charged below.
# Mode 0 and mode 1 preserve the accepted prior semantics exactly.
start=s.index('static bool32 SG331ScopeMode(');end=s.index('\nstatic bool32 SG331Scope(',start)
old=s[start:end];scope=old.replace('bool32 immunityPlan','u32 scopeMode')
for expr in ('gBattleMons[b].ability','gBattleMons[b].innates[j]'):
    before='(immunityPlan && (b&1) && SG333Quiet('+expr+'))'
    after='((b&1) && ((scopeMode==1 && SG333Quiet('+expr+')) || (scopeMode==2 && '+expr+'==ABILITY_ICE_SCALES)))'
    assert scope.count(before)==1;scope=scope.replace(before,after)
assert 'immunityPlan' not in scope;s=s[:start]+scope+s[end:]
# Distinct proof: a spread finisher after a single intervening hit. The
# previous strict early-KO proofs stay unchanged. No cumulative chip credit.
start=s.index('static u32 SG334EarlyPressure(');end=s.index('\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest',start)
code=s[start:end].replace('SG334EarlyPressure','SG335InterposedSpread').replace('!SG326Plain(a,attack,FALSE)','!SG331PlainSpread(a,attack)')
code=code.replace('if (!SG326Plain(v,m,v==h)) return 0;', 'if (!SG326Plain(v,m,v==h) && !SG331PlainSpread(v,m)) return 0;')
code=code.replace('/* Strict speed separation, no ties or uncertain timing. */\n    if (SGTacticalEffectiveSpeed(f)<=max(SGTacticalEffectiveSpeed(h),SGTacticalEffectiveSpeed(a))) return 0;', '''/* The healer acts before the enemy, which acts before the finisher.
     * Unlike334, replacing the healer's attack may allow an extra hit.
     * Charge the entire critical hit against existing recovery. */
    if (SGTacticalEffectiveSpeed(h)<=SGTacticalEffectiveSpeed(f)
        || SGTacticalEffectiveSpeed(f)<=SGTacticalEffectiveSpeed(a)) return 0;''')
code=code.replace('u32 lo,hi;bool32 known=FALSE;', 'bool32 known=FALSE;').replace('!SG273AttackRange(a,e,attack,&lo,&hi) || lo<gBattleMons[e].hp','SG331SpreadLow(a,e,attack)<gBattleMons[e].hp')
code=code.replace('|| !SGTacticalRecoveryEarly(h,e,MOVE_LIFE_DEW,m)','|| SGTacticalRecoveryEarly(h,e,MOVE_LIFE_DEW,m)')
# Explicit native Ice Scales multiplier is applied only to this proof.
# Round down, reserve two further HP for fixed-point rounding. No species policy.
code=code.replace('!SG331Scope(h)', '!SG331ScopeMode(h,2)')
code=code.replace('bool32 known=FALSE;', 'bool32 known=FALSE;\n        u32 lo=SG331SpreadLow(a,e,attack);\n        if (SGTacticalTrait(e,ABILITY_ICE_SCALES)) lo=lo/2>2?lo/2-2:0;')
code=code.replace('SG331SpreadLow(a,e,attack)<gBattleMons[e].hp','lo<gBattleMons[e].hp')
code=code.replace('/* Both allies survive independently BEFORE healing. The unavoidable\n     * early hit is not credited as added healing or reduced incoming damage. */\n    return gain;', '''/* Both survive even without the heal. Charge the worst possible
     * extra critical hit, never use it to inflate heal value. */
    u32 cost=max(peak[0],peak[2]);
    return gain>cost?gain-cost:0;''')
assert 'SG273AttackRange' not in code and 'return gain>cost' in code
anchor='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest';assert s.count(anchor)==1;s=s.replace(anchor,'\n/* Patch335: net-positive interposed recovery and full-current spread finish. */\n'+code+anchor)
anchor='''        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
#endif
#if SG_RECONSTRUCTION_DOUBLE_NOTICE_ENABLED''';assert s.count(anchor)==1
new=r'''        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
    if (gBattleTurnCounter && (forecast || prior) && (SGDoubleLiveMask()==7 || SGDoubleLiveMask()==13)
        && (SG326Plain(battler,info->moves[bestSlot],TRUE) || SG331PlainSpread(battler,info->moves[bestSlot])))
    {
        enum BattlerId f=IsBattlerAlive(1)?1:3;
        u32 bestDew=0;u8 ds=bestSlot,dt=bestTarget;
        for (u32 h=0;h<4;h+=2) for (u32 i=0;i<MAX_MON_MOVES;i++) {
            if (gBattleMons[h].moves[i]!=MOVE_LIFE_DEW || !SGTacticalMovePPAvailable(h,i)) continue;
            for (u32 j=0;j<MAX_MON_MOVES;j++) {
                enum Move m=gBattleMons[h^2].moves[j];u8 mine=battler==h?i:j,mt=battler==h?h:f;
                if (!SG331PlainSpread(h^2,m) || !SGTacticalMovePPAvailable(h^2,j)
                    || (r->unusableMask&(1u<<mine)) || !info->currentPp[mine]
                    || (prior && (prior->move!=(battler==h?m:MOVE_LIFE_DEW) || prior->target!=(battler==h?f:h)))) continue;
                u32 score=SG335InterposedSpread(h,f,m);
                if (score>bestDew) {bestDew=score;ds=mine;dt=mt;}
            }
        }
        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
#endif
#if SG_RECONSTRUCTION_DOUBLE_NOTICE_ENABLED'''
s=s.replace(anchor,new);o.write_text(s)
