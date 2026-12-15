from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='596fb74e25a3b86d81d7d5d1307f070a55d34a5db0a56c337c088b9ee99a577f';assert not o.exists()
# Separate first-use guard certificate; do not change any existing pair score.
a=s.index('/* Patch281: preventive mitigation fallback')
new='''/* Patch313: first-use Protect paired with a full-HP timely KO while
 * an opposing reserve is still unrevealed. Charge a full later round of
 * remaining visible critical damage to the guard, two to the partner,
 * plus the existing quarter-HP precaution per unrevealed replacement.
 * No repeated Protect, hidden information, next-turn target or healing credit. */
static u32 SG313GuardPair(const struct SG273Action acts[2],u32 reserves)
{
    if (!reserves || reserves>2) return 0;
    enum BattlerId h=acts[0].role==SG274_GUARD?0:2,a=h^2;
    const struct SG273Action *g=&acts[h/2],*k=&acts[a/2];
    if (g->role!=SG274_GUARD || g->move!=MOVE_PROTECT || k->role!=SG273_ATTACK
        || k->low<gBattleMons[k->target].hp || !SG274BeforeFoe(a,k->target,k->move)
        || SG274SplitDirect(h)) return 0;
    enum BattlerId remain=k->target^2;
    u32 late=0;if (!SG273Cleanup(remain,acts,&late)) return 0;
    bool32 rescue=FALSE;u32 minMargin=1000,sumMargin=0;
    for (u32 v=0;v<4;v+=2)
    {
        enum Type vt[3];GetBattlerTypes(v,FALSE,vt);
        u32 hp=gBattleMons[v].hp,maxhp=gBattleMons[v].maxHP,raw=0,remaining=0;
        for (u32 f=1;f<4;f+=2)
        {
            enum Type ft[3];GetBattlerTypes(f,FALSE,ft);
            struct SGTacticalThreat t=SGTacticalReadThreat(f,v);if (!t.known) return 0;
            u32 peak=0,ordinary=0;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j))
            {
                enum Move m=gBattleMons[f].moves[j];u32 pw=GetMovePower(m);
                if (!pw || SGTacticalMovePower(f,v,m)!=pw || MoveIgnoresTypeIfFlyingAndUngrounded(m)
                    || MoveIgnoresProtect(m) || MoveMakesContact(m) || SGTacticalRedirectRisk(f,v,m)
                    || SGTacticalTrait(f,ABILITY_UNSEEN_FIST) || SGTacticalTrait(f,ABILITY_TIDAL_DEITY)
                    || SGTacticalTrait(f,ABILITY_NULL_SPACE) || SGTacticalTrait(f,ABILITY_STALWART)
                    || SGTacticalTrait(f,ABILITY_PROPELLER_TAIL) || !SG274BeforeFoe(h,f,g->move)) return 0;
                u32 hi=max(IsBattleMovePhysical(m)?t.physical:t.special,SG143DamageRollsMode(f,v,m,ft,vt,pw,0,NULL,FALSE,FALSE).high);
                u32 crit=max(SG143DamageRollsMode(f,v,m,ft,vt,pw,0,NULL,TRUE,FALSE).high,
                    uq4_12_multiply_by_int_half_down(GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?UQ_4_12(1.5):UQ_4_12(2.0),hi)+1);
                ordinary=max(ordinary,hi);peak=max(peak,crit);
            }
            raw+=ordinary;if (f==remain) remaining+=peak;
        }
        if (!hp || !maxhp || SGTacticalPressure(v,vt)>raw) return 0;
        u32 precaution=reserves*((maxhp+3)/4);
        u32 cost=(v==h?remaining:2*remaining)+precaution;
        if (cost>=hp) return 0;
        if (v==h && remaining && 2*remaining+precaution>=hp) rescue=TRUE;
        u32 margin=(hp-cost)*1000/maxhp;minMargin=min(minMargin,margin);sumMargin+=margin;
    }
    return rescue?1000000+minMargin*100+sumMargin+1:0;
}

'''
s=s[:a]+new+s[a:]
old='''            if (originalViable) {bestSlot=os;bestTarget=ot;}
            if (best) goto sg137_selected;
        }
        if (!reserves && SG273Scope()'''
new='''            if (originalViable) {bestSlot=os;bestTarget=ot;}
            if (best) goto sg137_selected;
            /* Preserve all earlier replacement-aware pairs, then certify
             * the native guard and attack with the exact prior receipt. */
            if (modeled) for (u32 i=0;i<MAX_MON_MOVES;i++) for (u32 t=0;t<4;t++)
            {
                struct SG273Action a,b,pair[2];
                if ((r->unusableMask&(1u<<i)) || !info->currentPp[i]
                    || !SG273ActionRead(battler,info->moves[i],t,&a,TRUE)) continue;
                for (u32 j=0;j<MAX_MON_MOVES;j++) for (u32 u=0;u<4;u++)
                {
                    enum Move m=gBattleMons[battler^2].moves[j];
                    if (!SGTacticalMovePPAvailable(battler^2,j) || (prior && (prior->move!=m || prior->target!=u))
                        || !SG273ActionRead(battler^2,m,u,&b,TRUE)) continue;
                    if ((a.role==SG273_ATTACK && gBattleMons[battler].pp[i]<2+reserves)
                        || (b.role==SG273_ATTACK && gBattleMons[battler^2].pp[j]<2+reserves)) continue;
                    pair[battler/2]=a;pair[(battler^2)/2]=b;
                    u32 score=SG313GuardPair(pair,reserves);
                    if (score>best) {best=score;bestSlot=i;bestTarget=t;}
                }
            }
            if (best) goto sg137_selected;
        }
        if (!reserves && SG273Scope()'''
assert s.count(old)==1;s=s.replace(old,new);o.write_text(s)
