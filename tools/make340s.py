"""Experimental Strength Sap: direct accepted339, isolated new scope only."""
from pathlib import Path
import hashlib,sys
src,out=map(Path,sys.argv[1:]); raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='ceaeb039732302a410a5c419c9fb54e89d80a092c0a966da4ce9a97e94d29795'
s=raw.decode()
k='static bool32 SG331ScopeMode(enum BattlerId h,u32 scopeMode)'
assert s.count(k)==1
s=s.replace(k,'''/* Scope7: actor-only traits, noncontact/nonwind current hits, no held
 * items, field or status. Shadow Shield and Cursed Body are NOT credited
 * in raw survival or cleanup. A subsequent disabled move re-enters ordinary
 * native policy; all earlier pressure must be absent before Sap. */
static bool32 SG340SQuiet(enum BattlerId b,enum BattlerId h,enum Ability t)
{
    return SG339Quiet(b,h,t) || (b==h && (t==ABILITY_AFTERMATH || t==ABILITY_UNBURDEN
        || t==ABILITY_FLARE_BOOST || t==ABILITY_WIND_RIDER || t==ABILITY_CURSED_BODY
        || t==ABILITY_SHADOW_SHIELD || t==ABILITY_CHLOROPHYLL || t==ABILITY_LEAF_GUARD));
}
'''+k)
for t in ('gBattleMons[b].ability','gBattleMons[b].innates[j]'):
 k=f'!(scopeMode==6 && SG339Quiet(b,h,{t}))'; assert s.count(k)==1
 s=s.replace(k,k+f' && !(scopeMode==7 && SG340SQuiet(b,h,{t}))')
a=s.index('static bool32 SG339Growl('); z=s.index('\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest',a);f=s[a:z]
f=f.replace('static bool32 SG339Growl(enum BattlerId h, const struct SGTacticalPlan *prior)','static u32 SG340StrengthSap(enum BattlerId h,enum BattlerId target,const struct SGTacticalPlan *prior)')
f=f.replace('if (gBattleTurnCounter ||','if (gBattleTurnCounter>1 || target>=4 || IsOnPlayerSide(target)\n        || (gBattleTurnCounter && gLastResultingMoves[h]==MOVE_STRENGTH_SAP)\n        || gBattleMons[h].hp>=gBattleMons[h].maxHP ||')
f=f.replace('SG331ScopeMode(h,6)','SG331ScopeMode(h,7)').replace('MOVE_GROWL','MOVE_STRENGTH_SAP').replace('EFFECT_ATTACK_DOWN','EFFECT_STRENGTH_SAP').replace('GetMoveTarget(MOVE_STRENGTH_SAP)!=TARGET_BOTH','GetMoveTarget(MOVE_STRENGTH_SAP)!=TARGET_SELECTED').replace('GetBattlerMoveTargetType(h,MOVE_STRENGTH_SAP)!=TARGET_BOTH','GetBattlerMoveTargetType(h,MOVE_STRENGTH_SAP)!=TARGET_SELECTED').replace('|| !IsSoundMove(MOVE_STRENGTH_SAP)','|| IsSoundMove(MOVE_STRENGTH_SAP)')
f=f.replace('u32 peak[4]={0},gain[4]={0};','''/* Native BS_GetStatValue uses raw target Attack and its stage before
     * the drop. Scope7 requires neutral stages, no item or prior hit. */
    u32 recovery=min(gBattleMons[h].maxHP-gBattleMons[h].hp,(u32)gBattleMons[target].attack);
    if (recovery<gBattleMons[h].maxHP/8 || IsHealBlockPreventingMove(h,MOVE_STRENGTH_SAP)) return 0;
    u32 peak[4]={0},gain[4]={0};''')
f=f.replace('if (gSpecialStatuses[e].distortedTypeMatchups || SGTacticalStatusBlocked(e,MOVE_STRENGTH_SAP,et)','if (gSpecialStatuses[e].distortedTypeMatchups || !SG274BeforeFoe(h,e,MOVE_STRENGTH_SAP)) return 0;\n        if (e==target && (SGTacticalStatusBlocked(e,MOVE_STRENGTH_SAP,et)\n            || SGTacticalTrait(e,ABILITY_LIQUID_OOZE) || gProtectStructs[e].bounceMove')
f=f.replace('|| SGTacticalTrait(e,ABILITY_SOUNDPROOF)','')
f=f.replace('|| !SG167DropImpactMode(h,e,MOVE_STRENGTH_SAP,&impact,1,0)) return FALSE;','|| !SG167DropImpactMode(h,e,MOVE_STRENGTH_SAP,&impact,1,0))) return FALSE;')
f=f.replace('if (!IsBattleMovePhysical(m) || GetMoveEffect(m)!=EFFECT_HIT','bool32 phys=IsBattleMovePhysical(m);\n                if ((!phys && !IsBattleMoveSpecial(m)) || (e==target && !phys) || GetMoveEffect(m)!=EFFECT_HIT')
f=f.replace('MoveMakesContact(m) || IsSoundMove(m) || IsSlicingMove(m)','MoveMakesContact(m) || IsSoundMove(m) || IsWindMove(m) || IsSlicingMove(m)')
f=f.replace('u32 off=SGTacticalEnemyAttack(e,TRUE,gBattleMons[e].attack),def=SGTacticalStat(v,STAT_DEF),','u32 off=SGTacticalEnemyAttack(e,phys,phys?gBattleMons[e].attack:gBattleMons[e].spAttack),def=SGTacticalStat(v,phys?STAT_DEF:STAT_SPDEF),')
f=f.replace('if (!worst || impact.before[v/2]<=impact.after[v/2]) return FALSE;\n            peak[v]+=worst;gain[v]+=impact.before[v/2]-impact.after[v/2];','''if (!worst) return FALSE;
            peak[v]+=worst;
            if (e==target) {
                if (impact.before[v/2]<=impact.after[v/2]) return FALSE;
                gain[v]=impact.before[v/2]-impact.after[v/2];
            }''')
f=f.replace('Growl is opening-only; do not repeatedly stall.','One Sap action; do not repeatedly stall.')
f=f.replace('return peak[0]<gBattleMons[0].hp && peak[2]<gBattleMons[2].hp\n        && gain[0]>=gBattleMons[0].maxHP/16 && gain[2]>=gBattleMons[2].maxHP/16;','''/* No healing or lowered Attack credit in independent raw critical
     * survival. Require a real physical reduction for the teammate. */
    if (peak[0]>=gBattleMons[0].hp || peak[2]>=gBattleMons[2].hp
        || gain[a]<gBattleMons[a].maxHP/16) return 0;
    return recovery+gain[h]+gain[a];''')
assert 'SG340StrengthSap' in f and 'MOVE_GROWL' not in f
s=s[:z]+'\n'+f+s[z:]
k='    if (!screenFound && !sg293EarlierDrop && (forecast || prior)\n        && SG331PlainSpread(battler,info->moves[bestSlot]))\n        for (u32 i=0;i<MAX_MON_MOVES;i++) if (info->moves[i]==MOVE_GROWL'
assert s.count(k)==1
s=s.replace(k,'''    if (!screenFound && !sg293EarlierDrop && (forecast || prior)
        && SG331PlainSpread(battler,info->moves[bestSlot]))
    {
        u32 sapScore=0;u8 sapSlot=bestSlot,sapTarget=bestTarget;
        for (u32 i=0;i<MAX_MON_MOVES;i++) if (info->moves[i]==MOVE_STRENGTH_SAP
            && !(r->unusableMask&(1u<<i)) && info->currentPp[i])
            for (u32 f=1;f<4;f+=2) {
                u32 score=SG340StrengthSap(battler,f,prior);
                if (score>sapScore) {sapScore=score;sapSlot=i;sapTarget=f;}
            }
        if (sapScore) {bestSlot=sapSlot;bestTarget=sapTarget;}
    }
'''+k)
out.write_text(s)
