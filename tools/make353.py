"""Extend withdrawal to two Ice Scales foes when the first falls before acting."""
import hashlib
import sys
from pathlib import Path

parent, output = map(Path, sys.argv[1:])
assert hashlib.sha256(parent.read_bytes()).hexdigest() == '4b3e1072997ac3a2e3eac3279a912241676202d5304ed8da92913aae106d3428'
source = parent.read_text()
start = source.index('static bool32 SG140OrderUncertain(')
end = source.index('static bool32 SG141SpeedRescueMode(', start)
order = source[start:end]
order = order.replace('SG140OrderUncertain(enum BattlerId b)', 'SG140OrderUncertainForMove(enum BattlerId b, bool32 ignoreTriage)')
order = order.replace('SGTacticalTrait(b, ABILITY_TRIAGE)', '(!ignoreTriage && SGTacticalTrait(b, ABILITY_TRIAGE))')
order += '''static bool32 SG140OrderUncertain(enum BattlerId battler)
{
    return SG140OrderUncertainForMove(battler,FALSE);
}
'''
source = source[:start] + order + source[end:]
start = source.index('static bool32 SG331ScopeMode(')
end = source.index('static bool32 SG331Scope(', start)
scope = source[start:end]
scope = scope.replace('bool32 fastCover=scopeMode==13;', 'bool32 fastCover=scopeMode==13;\n    bool32 iceCover=scopeMode==14;')
scope = scope.replace('scopeMode!=11 && !fastCover &&', 'scopeMode!=11 && !fastCover && !iceCover &&')
scope = scope.replace('SG140OrderUncertain(b)', 'SG140OrderUncertainForMove(b,iceCover && b==(h^2))')
for trait in ['gBattleMons[b].ability', 'gBattleMons[b].innates[j]']:
    key = f'!(fastCover && SG352Quiet(b,h,{trait}))'
    assert scope.count(key) == 1
    scope = scope.replace(key, key+f'''
            && !(iceCover && (SG346Quiet({trait}) ||
                 (((b&1) && {trait}==ABILITY_ICE_SCALES) || (b==(h^2) && {trait}==ABILITY_TRIAGE))))''')
source = source[:start] + scope + source[end:]
start = source.index('static u32 SG346Cover(')
end = source.index('static u32 SG352RockBound(', start)
rule = source[start:end]

def replace(old, new):
    global rule
    assert rule.count(old) == 1, old
    rule = rule.replace(old, new)

replace('bool32 spread=!lastFoe && SG331PlainSpread(a,gLastMoves[a]);',
        '''bool32 spread=!lastFoe && SG331PlainSpread(a,gLastMoves[a]);
    bool32 iceCover=live==15 && !spread
        && (SGTacticalTrait(1,ABILITY_ICE_SCALES) || SGTacticalTrait(3,ABILITY_ICE_SCALES));''')
replace('!SG331ScopeMode(h,11)', '!SG331ScopeMode(h,iceCover?14:11)')
replace('if (!SG346Quiet(gBattleMons[b].ability) &&',
        '''if (!SG346Quiet(gBattleMons[b].ability)
            && !(iceCover && ((b&1) ? gBattleMons[b].ability==ABILITY_ICE_SCALES : (b==a && gBattleMons[b].ability==ABILITY_TRIAGE)))
            &&''')
replace('if (!SG346Quiet(gBattleMons[b].innates[i]) &&',
        '''if (!SG346Quiet(gBattleMons[b].innates[i])
                && !(iceCover && ((b&1) ? gBattleMons[b].innates[i]==ABILITY_ICE_SCALES : (b==a && gBattleMons[b].innates[i]==ABILITY_TRIAGE)))
                &&''')
replace('if (!support || gLastResultingMoves[a]!=support', 'if (!support || (iceCover && IsHealingMove(support)) || gLastResultingMoves[a]!=support')
replace('u32 cost=0,low[4]={0},power[4]={0},extraCost=0,actorPressure=0;bool32 danger=FALSE,finish=FALSE;',
        '''u32 cost=0,low[4]={0},power[4]={0},extraCost=0,actorPressure=0;
    u32 criticalCost[4]={0}, removed=0;
    bool32 danger=FALSE,finish=FALSE;''')
replace('if (lastFoe && SGTacticalTrait(f,ABILITY_ICE_SCALES)) {low[f]/=2; high=(high+1)/2+2;}',
        'if ((iceCover || lastFoe) && SGTacticalTrait(f,ABILITY_ICE_SCALES)) {low[f]/=2; high=(high+1)/2+2;}')
replace('cost+=foeCost;', 'criticalCost[f]=foeCost;\n        cost+=foeCost;')
replace('            finish=TRUE;', '            removed=f;\n            finish=TRUE;')
replace('|| 2*cost>=gBattleMons[a].hp))', '|| (!iceCover && 2*cost>=gBattleMons[a].hp)))')
replace('if (lastFoe && SGTacticalTrait(f,ABILITY_ICE_SCALES)) damage/=2;',
        'if ((iceCover || lastFoe) && SGTacticalTrait(f,ABILITY_ICE_SCALES)) damage/=2;')
replace('            if (spread) {\n                /* The partner acts first',
        '''            if (iceCover) {
                /* The continuing ally must have already chosen the certain
                 * knockout. It acts before either opponent at equal priority. */
                if (ar->phase!=SG_RECEIPT_MANUAL || prior.target!=removed
                    || prior.move!=support || SGTacticalEffectiveSpeed(a)<=SGTacticalEffectiveSpeed(f))
                    return PARTY_SIZE;
                if (f==removed) continue;
                u32 remaining=gBattleMons[f].hp;
                u32 rounds=0, incoming=1; /* Entry against the surviving foe. */
                bool32 reserveFirst=GetMonData(mon,MON_DATA_SPEED)>SGTacticalEffectiveSpeed(f);
                for (u32 turn=0; turn<4 && remaining;turn++) {
                    rounds++;
                    u32 early=low[f]+(reserveFirst?damageFloor:0);
                    if (early>=remaining) {remaining=0;break;}
                    incoming++;
                    u32 together=low[f]+damageFloor;
                    remaining=remaining>together?remaining-together:0;
                }
                /* PP covers the turn spent finishing the first foe too. */
                bool32 enough=FALSE, reserveEnough=FALSE;
                for (u32 j=0;j<MAX_MON_MOVES;j++) {
                    if (gBattleMons[a].moves[j]==support && gBattleMons[a].pp[j]>rounds) enough=TRUE;
                    if (GetMonData(mon,MON_DATA_MOVE1+j)==hit && GetMonData(mon,MON_DATA_PP1+j)>=rounds)
                        reserveEnough=TRUE;
                }
                if (remaining || !enough || !reserveEnough
                    || incoming*criticalCost[f]>=gBattleMons[a].hp || incoming*foeCost>=hp)
                    return PARTY_SIZE;
                continue;
            }
            if (spread) {
                /* The partner acts first''')
replace('if ((spread ? spent+extraSpent : 2*spent)<hp)', 'if (iceCover || (spread ? spent+extraSpent : 2*spent)<hp)')
output.write_text(source[:start] + rule + source[end:])
