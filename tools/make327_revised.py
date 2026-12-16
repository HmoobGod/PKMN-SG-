from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='6d328dd9c76244da13307995ac8872d5388e01f32c9aa1ae78b9303c736242e9';assert not o.exists();s=raw.decode()
# Separate late recovery certificate. Reuse existing clean-field scope without
# altering the accepted redirection function or earlier heal selectors.
a=s.index('static bool32 SG326Scope(');b=s.index('static u32 SG326Redirect(',a)
scope=s[a:b].replace('SG326Scope','SG327Scope').replace('SG326Quiet','SG327Quiet')
code=r'''
/* Late cooperative Heal Pulse: one observed HP gain, full critical damage
 * for the entire remaining cleanup, independently to each teammate. No
 * future healing, helpful enemy targeting or helper damage credited. */
static bool32 SG327Quiet(enum BattlerId b,enum BattlerId h,enum Ability t)
{
    switch (t) {
    case ABILITY_NONE: case ABILITY_SOUNDPROOF: case ABILITY_SAND_VEIL:
    case ABILITY_STRONG_JAW: case ABILITY_UNSTOPPABLE: case ABILITY_KEEN_EYE:
    case ABILITY_SWIFT_SWIM: return TRUE;
    case ABILITY_POISON_POINT: return (b&1)!=0;
    case ABILITY_MIMICRY: case ABILITY_SYNCHRONIZE: return b==h;
    case ABILITY_THICK_FAT: case ABILITY_SLUSH_RUSH: case ABILITY_WATER_VEIL:
        return b==(h^2); /* clean field, ordinary noncontact no-status hits */
    default: return FALSE;
    }
}
'''+scope+r'''
static u32 SG327Pulse(enum BattlerId h,enum BattlerId f,enum Move attack,u32 pp)
{
    enum BattlerId a=h^2;enum Move heal=MOVE_HEAL_PULSE;
    u32 own=gBattleMons[a].hp,mhp=gBattleMons[a].maxHP;
    if (!gBattleTurnCounter || SGDoubleLiveMask()!=(15^(1u<<(f^2)))
        || !IsBattlerAlive(f) || !own || !mhp || own>=mhp || mhp-own<mhp/4
        || !SG327Scope(h) || !SG252ProtectionAlternative(h,heal)
        || !SG326Plain(a,attack,FALSE) || !SG253Legal(a,attack)
        || SGTacticalRecoveryEarly(h,a,heal,attack)
        || SGTacticalEffectiveSpeed(h)<=SGTacticalEffectiveSpeed(f)
        || SGTacticalEffectiveSpeed(f)<=SGTacticalEffectiveSpeed(a)) return 0;
    u32 lo,hi;
    if (!SG273AttackRange(a,f,attack,&lo,&hi) || !lo) return 0;
    u32 rounds=(gBattleMons[f].hp+lo-1)/lo;
    if (!rounds || rounds>3 || pp<rounds) return 0;
    enum Type ft[3];GetBattlerTypes(f,FALSE,ft);
    for (u32 v=0;v<4;v+=2) {
        enum Type vt[3];GetBattlerTypes(v,FALSE,vt);
        struct SGTacticalThreat t=SGTacticalReadThreat(f,v);
        u32 peak=0,ordinary=0;bool32 known=FALSE;
        if (!t.known) return 0;
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j)) {
            enum Move m=gBattleMons[f].moves[j];known=TRUE;
            if (!SG326Plain(f,m,FALSE) || gBattleMons[f].pp[j]<rounds
                || SGTacticalRecoveryEarly(h,f,heal,m) || SGTacticalRedirectRisk(f,v,m)
                || SGTacticalMovePower(f,v,m)!=GetMovePower(m)) return 0;
            /* Thick Fat can reduce the real hit, but no such reduction is
             * relied on for the bound. Exclude those types entirely. */
            if (GetMoveType(m)==TYPE_FIRE || GetMoveType(m)==TYPE_ICE) return 0;
            u32 d=max(t.special,SG143DamageRollsMode(f,v,m,ft,vt,GetMovePower(m),0,NULL,FALSE,FALSE).high);
            u32 c=max(SG143DamageRollsMode(f,v,m,ft,vt,GetMovePower(m),0,NULL,TRUE,FALSE).high,
                uq4_12_multiply_by_int_half_down(GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?UQ_4_12(1.5):UQ_4_12(2.0),d)+1);
            ordinary=max(ordinary,d);peak=max(peak,c);
        }
        if (!known || SGTacticalPressure(v,vt)>ordinary) return 0;
        u32 cost=rounds*peak;
        if (v==a) {
            u32 after=min(mhp,own+mhp/2);
            /* Even the worst complete finish with only the immediate heal
             * must preserve more HP than the current amount. */
            if (after<=own+cost+4) return 0;
        } else if (cost>=gBattleMons[h].hp) return 0;
    }
    /* No unknown alternatives or faster possible helper KO; an ordinary
     * spread attack is charged as a full single-target hit for this veto. */
    for (u32 v=0;v<4;v+=2) for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(v,j)) {
        enum Move m=gBattleMons[v].moves[j];
        if (v==h && m==heal) continue;
        if (!SG326Plain(v,m,v==h) || !SG253Legal(v,m)) return 0;
        if (v==h) {
            enum Type ht[3];GetBattlerTypes(h,FALSE,ht);
            u32 upper=SG143DamageRollsMode(h,f,m,ht,ft,GetMovePower(m),0,NULL,TRUE,FALSE).high;
            if (upper>=gBattleMons[f].hp || SGTacticalPlainRange(h,f,m,ht).high>=gBattleMons[f].hp) return 0;
        }
    }
    return 1000-rounds*10;
}
'''
anchor='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest(enum BattlerId battler, u8 *slot, u8 *target)';assert s.count(anchor)==1;s=s.replace(anchor,'\n'+code+anchor)
block=r'''
    /* Reconsider only an ordinary direct attack after prior selection.
     * Never displace an already selected status/guard/support action.
     * Late-only; full critical-safe independent finish required. */
    if ((forecast || prior) && gBattleTurnCounter
        && (SGDoubleLiveMask()==7 || SGDoubleLiveMask()==13)
        && SG326Plain(battler,info->moves[bestSlot],TRUE))
    {
        u32 best=0;u32 f=IsBattlerAlive(1)?1:3;
        for (u32 h=0;h<4;h+=2) for (u32 i=0;i<MAX_MON_MOVES;i++)
        {
            if (gBattleMons[h].moves[i]!=MOVE_HEAL_PULSE || !SGTacticalMovePPAvailable(h,i)) continue;
            for (u32 j=0;j<MAX_MON_MOVES;j++)
            {
                enum Move m=gBattleMons[h^2].moves[j];u8 mine=battler==h?i:j,mt=battler==h?h^2:f;
                if (!SGTacticalMovePPAvailable(h^2,j) || (r->unusableMask&(1u<<mine)) || !info->currentPp[mine]
                    || (battler!=h && !prior && (bestSlot!=mine || bestTarget!=mt))
                    || (prior && (prior->move!=(battler==h?m:MOVE_HEAL_PULSE) || prior->target!=(battler==h?f:battler)))) continue;
                u32 score=SG327Pulse(h,f,m,gBattleMons[h^2].pp[j]);
                if (score>best) {best=score;bestSlot=mine;bestTarget=mt;}
            }
        }
    }
'''
anchor='sg137_selected:;\n#endif';assert s.count(anchor)==1;s=s.replace(anchor,'sg137_selected:;\n'+block+'#endif');o.write_text(s)
