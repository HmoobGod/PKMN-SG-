"""Experimental adaptive first-midbattle damaging mitigation; accepted339 only."""
from pathlib import Path
import hashlib,sys
src,out=map(Path,sys.argv[1:]);raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='ceaeb039732302a410a5c419c9fb54e89d80a092c0a966da4ce9a97e94d29795'
s=raw.decode()
code=r'''
/* Patch340 retry: compare damage AND protection, not a zero-damage Growl
 * override. Retain native admission, full raw critical survival and possible
 * KO priority. Only reconsider an actual ordinary spread after round one. */
static u32 SG340RBound(enum BattlerId a,enum BattlerId f,enum Move m,bool32 upper)
{
    enum Type at[3],ft[3];GetBattlerTypes(a,FALSE,at);GetBattlerTypes(f,FALSE,ft);
    u32 p=GetMovePower(m),off=SGTacticalStat(a,STAT_SPATK),def=SGTacticalStat(f,STAT_SPDEF);
    if (!p || !off || !def || (GetMoveType(m)==TYPE_FAIRY &&
        (SGTacticalTrait(0,ABILITY_FAIRY_AURA)||SGTacticalTrait(1,ABILITY_FAIRY_AURA)||SGTacticalTrait(2,ABILITY_FAIRY_AURA)||SGTacticalTrait(3,ABILITY_FAIRY_AURA)))) return 0;
    u32 d=CalculateBaseDamage(p,off,gBattleMons[a].level,def);
    u32 spread=SGTacticalSpread(a,f,m),mod=SGTacticalTypeModifier(GetMoveType(m),ft);
    if (!mod || !spread) return 0;
    if (upper) {
        d=(d*spread+4095)/4096+1;
        d=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*d+1)/2:2*d;
        if (SGTacticalType(at,GetMoveType(m))) d=(3*d+1)/2;
        d=(d*mod+4095)/4096+4;
        return max(d,SG143DamageRollsMode(a,f,m,at,ft,p,0,NULL,TRUE,FALSE).high+4);
    }
    d=d*spread/4096;d=d*DMG_ROLL_PERCENT_LO/100;
    if (SGTacticalType(at,GetMoveType(m))) d=d*3/2;
    d=d*mod/4096;d=d>2?d-2:0;
    d=min(d,min(SG143DamageRollsMode(a,f,m,at,ft,p,0,NULL,FALSE,FALSE).low,
        SGTacticalDamageRange(a,f,m,at,ft).low));
    if (SGTacticalTrait(f,ABILITY_ICE_SCALES)) d=d/2>2?d/2-2:0;
    return d;
}
static bool32 SG340RAdaptive(enum BattlerId h,enum Move ordinary,const struct SGTacticalPlan *prior)
{
    enum BattlerId a=h^2;
    if (gBattleTurnCounter!=1 || SGDoubleLiveMask()!=15 || gAbsentBattlerFlags
        || !SG331PlainSpread(h,ordinary) || !SG331PlainSpread(a,gLastResultingMoves[a])
        || gLastMoves[h]!=ordinary || gLastResultingMoves[h]!=ordinary
        || gLastMoves[a]!=gLastResultingMoves[a]
        || !SG336RSpreadDrop(h,MOVE_STRUGGLE_BUG)) return FALSE;
    u32 benefit[4]={0},cost=0;
    for (u32 f=1;f<4;f+=2) {
        if (gBattleMons[f].hp==gBattleMons[f].maxHP || gBattleMons[f].statStages[STAT_SPATK]!=DEFAULT_STAT_STAGE) return FALSE;
        struct SGTacticalDropImpact imp={0};
        if (!SG167DropImpactMode(h,f,MOVE_STRUGGLE_BUG,&imp,0,1)) return FALSE;
        u32 best[4]={0},low[4]={0},reflection=0;
        for (u32 v=0;v<4;v+=2) {
            if (imp.before[v/2]<=imp.after[v/2]) return FALSE;
            benefit[v]+=imp.before[v/2]-imp.after[v/2];
            /* Full HP upper reflection bound: the certified full raw critical
             * survival gate already excludes any larger individual hit. */
            if (SGTacticalTrait(v,ABILITY_FORCE_RETURN)) reflection=max(reflection,(gBattleMons[v].hp*30+99)/100+1);
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(v,j)) {
                enum Move m=gBattleMons[v].moves[j];
                bool32 drop=v==h && m==MOVE_STRUGGLE_BUG;
                if (!drop && (!SG331PlainSpread(v,m) || !SG331SpreadLow(v,f,m))) return FALSE;
                u32 hi=SG340RBound(v,f,m,TRUE),lo=SG340RBound(v,f,m,FALSE);
                if (!hi || !lo) return FALSE;
                best[v]=max(best[v],hi);
                if (!drop) {
                    if (gBattleMons[v].pp[j]<3 || (v==a && prior && (prior->move!=m || prior->target!=GetOpposingSideBattler(a)))) return FALSE;
                    low[v]=low[v]?min(low[v],lo):lo;
                }
            }
            if (!low[v] || !best[v]) return FALSE;
        }
        if (best[0]+best[2]+reflection>=gBattleMons[f].hp) return FALSE;
        u32 d=SG340RBound(h,f,MOVE_STRUGGLE_BUG,FALSE);
        u32 normal=SG340RBound(h,f,ordinary,TRUE);
        if (!d || !normal || d+low[a]+2*(low[h]+low[a])<gBattleMons[f].hp) return FALSE;
        /* Compare modelled noncritical damage saved with a pessimistic
         * offensive opportunity cost. No promised future damage reduction. */
        enum Type ht[3],ft[3];GetBattlerTypes(h,FALSE,ht);GetBattlerTypes(f,FALSE,ft);
        normal=SGTacticalDamageRange(h,f,ordinary,ht,ft).high;
        cost+=normal>d?normal-d:0;
    }
    return benefit[0]>=gBattleMons[0].maxHP/16 && benefit[2]>=gBattleMons[2].maxHP/16
        && min(benefit[0],benefit[2])>cost;
}

'''
anchor='\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest(enum BattlerId battler, u8 *slot, u8 *target)'
assert s.count(anchor)==1;s=s.replace(anchor,'\n'+code+anchor)
hook='    if (!screenFound && !sg293EarlierDrop && (forecast || prior)\n        && SG331PlainSpread(battler,info->moves[bestSlot]))\n        for (u32 i=0;i<MAX_MON_MOVES;i++) if (info->moves[i]==MOVE_GROWL'
assert s.count(hook)==1
s=s.replace(hook,'''    if (!screenFound && !sg293EarlierDrop && (forecast || prior)
        && SG331PlainSpread(battler,info->moves[bestSlot]))
        for (u32 i=0;i<MAX_MON_MOVES;i++) if (info->moves[i]==MOVE_STRUGGLE_BUG
            && !(r->unusableMask&(1u<<i)) && info->currentPp[i]
            && SG340RAdaptive(battler,info->moves[bestSlot],prior))
        {bestSlot=i;bestTarget=GetOpposingSideBattler(battler);break;}
'''+hook)
out.write_text(s)
