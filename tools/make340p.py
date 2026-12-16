"""Patch340 priority mitigation candidate; direct accepted339 only."""
from pathlib import Path
import hashlib,sys
src,out=map(Path,sys.argv[1:]);raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='ceaeb039732302a410a5c419c9fb54e89d80a092c0a966da4ce9a97e94d29795'
s=raw.decode()
# New isolated scope: only actor's Honey Gather (postbattle) and Cheek Pouch
# (berry consumption) are quiet with all item slots empty and ordinary hits.
anchor='static bool32 SG331ScopeMode(enum BattlerId h,u32 scopeMode)'
assert s.count(anchor)==1
s=s.replace(anchor,'''static bool32 SG340PQuiet(enum BattlerId b,enum BattlerId h,enum Ability t)
{
    return SG339Quiet(b,h,t) || (b==h && (t==ABILITY_HONEY_GATHER || t==ABILITY_CHEEK_POUCH));
}
'''+anchor)
for t in ('gBattleMons[b].ability','gBattleMons[b].innates[j]'):
 k=f'!(scopeMode==6 && SG339Quiet(b,h,{t}))';assert s.count(k)==1
 s=s.replace(k,k+f' && !(scopeMode==7 && SG340PQuiet(b,h,{t}))')
# Reuse exact Growl certificate's independent full-critical safety and KO bounds.
a=s.index('static bool32 SG339Growl(');z=s.index('\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest',a);f=s[a:z]
f=f.replace('static bool32 SG339Growl(enum BattlerId h, const struct SGTacticalPlan *prior)','static u32 SG340PriorityEyes(enum BattlerId h,enum BattlerId target,enum Move ordinary,const struct SGTacticalPlan *prior)')
f=f.replace('if (gBattleTurnCounter ||','if (gBattleTurnCounter!=1 || target>=4 || IsOnPlayerSide(target) ||\n        !SG331PlainSpread(h,ordinary) || gLastMoves[h]!=ordinary || gLastResultingMoves[h]!=ordinary\n        || !SG331PlainSpread(a,gLastResultingMoves[a]) || gLastMoves[a]!=gLastResultingMoves[a]\n        || SGTacticalEffectiveSpeed(h)>=SGTacticalEffectiveSpeed(target) ||')
f=f.replace('SG331ScopeMode(h,6)','SG331ScopeMode(h,7)').replace('MOVE_GROWL','MOVE_BABY_DOLL_EYES').replace('!=TARGET_BOTH','!=TARGET_SELECTED').replace('GetMovePriority(MOVE_BABY_DOLL_EYES)!=0','GetMovePriority(MOVE_BABY_DOLL_EYES)!=1').replace('|| !IsSoundMove(MOVE_BABY_DOLL_EYES)','|| IsSoundMove(MOVE_BABY_DOLL_EYES)')
f=f.replace('u32 peak[4]={0},gain[4]={0};','u32 peak[4]={0},gain[4]={0},threat[4]={0},other[4]={0};')
f=f.replace('if (gSpecialStatuses[e].distortedTypeMatchups || SGTacticalStatusBlocked(e,MOVE_BABY_DOLL_EYES,et)','if (gSpecialStatuses[e].distortedTypeMatchups || gBattleMons[e].hp==gBattleMons[e].maxHP) return FALSE;\n        if (e==target && (SGTacticalStatusBlocked(e,MOVE_BABY_DOLL_EYES,et)\n            || gProtectStructs[e].bounceMove || SGTacticalSideTrait(e,ABILITY_DAZZLING)\n            || SGTacticalSideTrait(e,ABILITY_QUEENLY_MAJESTY) || SGTacticalSideTrait(e,ABILITY_ARMOR_TAIL)')
f=f.replace('|| SGTacticalTrait(e,ABILITY_SOUNDPROOF)','')
f=f.replace('|| !SG167DropImpactMode(h,e,MOVE_BABY_DOLL_EYES,&impact,1,0)) return FALSE;','|| !SG167DropImpactMode(h,e,MOVE_BABY_DOLL_EYES,&impact,1,0))) return FALSE;')
f=f.replace('if (!IsBattleMovePhysical(m) || GetMoveEffect(m)!=EFFECT_HIT','bool32 phys=IsBattleMovePhysical(m);\n                if ((!phys && !IsBattleMoveSpecial(m)) || GetMoveEffect(m)!=EFFECT_HIT')
f=f.replace('u32 off=SGTacticalEnemyAttack(e,TRUE,gBattleMons[e].attack),def=SGTacticalStat(v,STAT_DEF),','if (e==target && !phys) return FALSE;\n                u32 off=SGTacticalEnemyAttack(e,phys,phys?gBattleMons[e].attack:gBattleMons[e].spAttack),def=SGTacticalStat(v,phys?STAT_DEF:STAT_SPDEF),')
f=f.replace('if (!worst || impact.before[v/2]<=impact.after[v/2]) return FALSE;\n            peak[v]+=worst;gain[v]+=impact.before[v/2]-impact.after[v/2];','if (!worst) return FALSE;\n            peak[v]+=worst;\n            if (e==target) {\n                if (impact.before[v/2]<=impact.after[v/2]) return FALSE;\n                gain[v]=impact.before[v/2]-impact.after[v/2];threat[v]=worst;\n            } else other[v]=worst;')
f=f.replace('Growl is opening-only; do not repeatedly stall.','Priority support is first-midbattle only; do not repeatedly stall.')
f=f.replace('return peak[0]<gBattleMons[0].hp && peak[2]<gBattleMons[2].hp\n        && gain[0]>=gBattleMons[0].maxHP/16 && gain[2]>=gBattleMons[2].maxHP/16;','''if (peak[0]>=gBattleMons[0].hp || peak[2]>=gBattleMons[2].hp) return 0;
    /* Require a meaningful independently dominant threat to at least one
     * ally, positive modeled benefit to both, no credit in raw safety. */
    if (!((threat[0]>other[0] && gain[0]>=gBattleMons[0].maxHP/16)
        || (threat[2]>other[2] && gain[2]>=gBattleMons[2].maxHP/16))) return 0;
    return gain[0]+gain[2];''')
assert f.count('SG340PriorityEyes')==1 and 'MOVE_GROWL' not in f
# Reconcile actual prior opening debuff, never repeat same foe. Raw full-critical
# survival and possible immediate KO protection remain independent of that drop.
k='(scopeMode==5 && (b&1) && j==STAT_ATK && gBattleMons[b].statStages[j]<DEFAULT_STAT_STAGE)'
assert s.count(k)==1
s=s.replace(k,k+' && !(scopeMode==7 && (b&1) && j==STAT_ATK && gBattleMons[b].statStages[j]==DEFAULT_STAT_STAGE-1)')
f=f.replace('enum Move ordinary,const struct SGTacticalPlan *prior)','enum Move ordinary,const struct SGTacticalPlan *prior,enum BattlerId previousTarget)')
a=f.index('    if (gBattleTurnCounter!=1');b=f.index(' || SGDoubleLiveMask()!=15',a)
f=f[:a]+'''    bool32 opening=gBattleTurnCounter==0;
    if (target>=4 || IsOnPlayerSide(target) || gBattleTurnCounter>1
        || (opening && (ordinary!=MOVE_BABY_DOLL_EYES || previousTarget>=4 || IsOnPlayerSide(previousTarget)
            || previousTarget==target || gBattleMons[1].statStages[STAT_ATK]!=DEFAULT_STAT_STAGE
            || gBattleMons[3].statStages[STAT_ATK]!=DEFAULT_STAT_STAGE))
        || (!opening && (!SG331PlainSpread(h,ordinary) || gLastMoves[h]!=MOVE_BABY_DOLL_EYES
            || gLastResultingMoves[h]!=MOVE_BABY_DOLL_EYES
            || !SG331PlainSpread(a,gLastResultingMoves[a]) || gLastMoves[a]!=gLastResultingMoves[a]
            || gBattleMons[target].statStages[STAT_ATK]!=DEFAULT_STAT_STAGE
            || gBattleMons[target^2].statStages[STAT_ATK]!=DEFAULT_STAT_STAGE-1))
        || SGTacticalEffectiveSpeed(h)>=SGTacticalEffectiveSpeed(target)'''+f[b:]
f=f.replace('|| gBattleMons[e].hp==gBattleMons[e].maxHP','|| (!opening && gBattleMons[e].hp==gBattleMons[e].maxHP)')
f=f.replace('    return gain[0]+gain[2];','''    if (opening) {
        struct SGTacticalDropImpact old={0};
        if (!SG167DropImpactMode(h,previousTarget,MOVE_BABY_DOLL_EYES,&old,1,0)) return 0;
        if (old.before[0]<old.after[0] || old.before[1]<old.after[1]
            || gain[0]<=old.before[0]-old.after[0] || gain[2]<=old.before[1]-old.after[1]) return 0;
    }
    return gain[0]+gain[2];''')
z=s.index('\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest',s.index('static bool32 SG339Growl('))
s=s[:z]+'\n'+f+s[z:]
hook='sg137_selected:;'
assert s.count(hook)==1
# Do not bypass previous selected-support goto paths.
s=s.replace(hook,'''    if (!screenFound && !sg293EarlierDrop && (forecast || prior)
        && (SG331PlainSpread(battler,info->moves[bestSlot]) || info->moves[bestSlot]==MOVE_BABY_DOLL_EYES))
    {
        u32 eyesScore=0;u8 eyesSlot=bestSlot,eyesTarget=bestTarget;
        for (u32 i=0;i<MAX_MON_MOVES;i++) if (info->moves[i]==MOVE_BABY_DOLL_EYES
            && !(r->unusableMask&(1u<<i)) && info->currentPp[i])
            for (u32 f=1;f<4;f+=2) {
                u32 score=SG340PriorityEyes(battler,f,info->moves[bestSlot],prior,bestTarget);
                if (score>eyesScore) {eyesScore=score;eyesSlot=i;eyesTarget=f;}
            }
        if (eyesScore) {bestSlot=eyesSlot;bestTarget=eyesTarget;}
    }
'''+hook)
out.write_text(s)
