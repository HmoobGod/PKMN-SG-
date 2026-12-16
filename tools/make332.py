from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='64cf0e69a8624dafbfe5b4e249984c86b14358f0901007e0f7f54fd7b90754ef';assert not o.exists();s=raw.decode()
# Direct from accepted331. Do not integrate the earlier two-hit trial.
# Reuse the exact 330 finishing proof for the already admitted 331 spread
# family after a real previous spread execution; only one remaining enemy.
start=s.index('static u32 SG330FinishingDew(');end=s.index('\n\nstatic bool32 SG331Quiet',start)
code=s[start:end].replace('SG330FinishingDew','SG332StaggeredFinish').replace('!SG326Plain(a,attack,FALSE)','!SG331PlainSpread(a,attack)').replace('!SG328ScheduleScope(h)','!SG331Scope(h)').replace('if (!SG326Plain(v,m,v==h)) return 0;','if (!SG326Plain(v,m,TRUE) && !SG331PlainSpread(v,m)) return 0;').replace('''    u32 lo,hi;
    if ((SGTacticalTrait(f,ABILITY_THICK_FAT) && (GetMoveType(attack)==TYPE_FIRE || GetMoveType(attack)==TYPE_ICE))
        || !SG273AttackRange(a,f,attack,&lo,&hi) || lo<gBattleMons[f].hp
        || !SG274BeforeFoe(a,f,attack)) return 0;''','''    if (SG331SpreadLow(a,f,attack)<gBattleMons[f].hp
        || !SG274BeforeFoe(a,f,attack)) return 0;''')
# Existing 330 demands one full quarter deficit; 331 spread finishing
# accepts a meaningful capped gain of at least one eighth of smaller maxHP.
# Use the exact accepted331 threshold for spread finishing, no future damage.
code=code.replace('u32 gain=0; bool32 full=FALSE;', 'u32 gain=0;').replace('        if (amount==maxhp/4) full=TRUE;\n','').replace('if (!full || !SG331Scope(h)', 'if (gain<min(gBattleMons[h].maxHP,gBattleMons[a].maxHP)/8 || !SG331Scope(h)')
assert 'SG273AttackRange' not in code and 'full=FALSE' not in code and 'SG331SpreadLow' in code
anchor='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest';assert s.count(anchor)==1;s=s.replace(anchor,'\n/* Patch332: actual prior spread, one live opponent, guaranteed timely\n * full-current finish. No future attack or reflected damage credit. */\n'+code+'\n'+anchor)
# Separate hook AFTER both accepted finishing paths. If any older support
# was selected (including Life Dew), never override it. Same receipt and
# native request/mask checks, native anchor for the remaining target.
anchor='''        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
#endif
#if SG_RECONSTRUCTION_DOUBLE_NOTICE_ENABLED''';assert s.count(anchor)==1
new=r'''        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
    /* Staggered spread cleanup: do not displace any existing support or
     * guard. The surviving opponent must fall before its earliest action. */
    if (gBattleTurnCounter && (SGDoubleLiveMask()==7 || SGDoubleLiveMask()==13)
        && (forecast || prior) && (SG326Plain(battler,info->moves[bestSlot],TRUE)
            || SG331PlainSpread(battler,info->moves[bestSlot])))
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
                u32 score=SG332StaggeredFinish(h,f,m);
                if (score>bestDew) {bestDew=score;ds=mine;dt=mt;}
            }
        }
        if (bestDew) {bestSlot=ds;bestTarget=dt;}
    }
#endif
#if SG_RECONSTRUCTION_DOUBLE_NOTICE_ENABLED'''
s=s.replace(anchor,new);o.write_text(s)
