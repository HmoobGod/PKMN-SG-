"""Proactive withdrawal when a continued spread attack enables safe cleanup."""
from pathlib import Path
import hashlib, sys
parent, out = map(Path, sys.argv[1:])
assert hashlib.sha256(parent.read_bytes()).hexdigest() == '21c881538d7078e62829d2e47ea4808d8361e93b223536368f75545ed73dfbca'
s = parent.read_text()
a=s.index('static u32 SG346Cover(')
z=s.index('static u32 SG276Reserve(',a)
t=s[a:z]
def change(old,new):
 global t
 assert t.count(old)==1,old
 t=t.replace(old,new)
change('bool32 lastFoe=live==7 || live==13;', '''bool32 lastFoe=live==7 || live==13;
    bool32 spread=!lastFoe && SG331PlainSpread(a,gLastMoves[a]);''')
change('|| gBattleMons[h].hp>=gBattleMons[h].maxHP','|| (!spread && gBattleMons[h].hp>=gBattleMons[h].maxHP)')
change('if (!SG346Quiet(gBattleMons[b].ability))','if (!SG346Quiet(gBattleMons[b].ability) && !(spread && b==a && SG331Quiet(b,h,gBattleMons[b].ability)))')
change('if (!SG346Quiet(gBattleMons[b].innates[i])','if (!SG346Quiet(gBattleMons[b].innates[i]) && !(spread && b==a && SG331Quiet(b,h,gBattleMons[b].innates[i]))')
change('|| SGTacticalTypeModifier(TYPE_WATER,at)>2048','|| (!spread && SGTacticalTypeModifier(TYPE_WATER,at)>2048)')
change('!SG326Plain(a,m,FALSE) || GetMoveType(m)!=TYPE_GRASS','(spread ? !SG331PlainSpread(a,m) : (!SG326Plain(a,m,FALSE) || GetMoveType(m)!=TYPE_GRASS))')
change('u32 cost=0,low[4]={0},power[4]={0};','u32 cost=0,low[4]={0},power[4]={0},extraCost=0,actorPressure=0;')
change('if (!SG273AttackRange(a,f,support,&low[f],&high)', '''if (spread) {
            low[f]=SG331SpreadLow(a,f,support);
            high=SGTacticalDamageRange(a,f,support,at,ft).high;
        }
        if ((!spread && !SG273AttackRange(a,f,support,&low[f],&high))''')
change('u32 high=0,peak=0,worst=0;', 'u32 high=0,peak=0,worst=0,actorWorst=0;')
change('if (SGTacticalDamageRange(f,h,m,ft,ht).high>=gBattleMons[h].hp) danger=TRUE;', 'actorWorst=max(actorWorst,SGTacticalDamageRange(f,h,m,ft,ht).high);')
change('cost+=max(worst,SG346WaterCost(f,power[f],SGTacticalStat(a,STAT_SPDEF),at));','''u32 foeCost=max(worst,SG346WaterCost(f,power[f],SGTacticalStat(a,STAT_SPDEF),at));
        cost+=foeCost;
        extraCost=max(extraCost,foeCost);
        actorPressure+=actorWorst;
        if (actorWorst>=gBattleMons[h].hp) danger=TRUE;''')
change('if (!danger || (!lastFoe && !finish) || (lastFoe && finish) || 2*cost>=gBattleMons[a].hp)', '''if (spread ? (finish || actorPressure<gBattleMons[h].hp || cost+extraCost>=gBattleMons[a].hp || ar->phase==SG_RECEIPT_MANUAL)
               : (!danger || (!lastFoe && !finish) || (lastFoe && finish) || 2*cost>=gBattleMons[a].hp))''')
change('u32 entry=0,spent=0;', 'u32 entry=0,spent=0,extraSpent=0;')
change('spent+=SG346WaterCost(f,power[f],GetMonData(mon,MON_DATA_SPDEF),types);','''u32 foeCost=SG346WaterCost(f,power[f],GetMonData(mon,MON_DATA_SPDEF),types);
            spent+=foeCost;
            extraSpent=max(extraSpent,foeCost);''')
change('u32 damageFloor=damage-2;', '''u32 damageFloor=damage-2;
            if (spread) {
                /* The partner acts first on the entry turn too. Either
                 * reserve target must fall on turn two. Apply the spread
                 * reduction even on turn three against the surviving foe. */
                if (GetMonData(mon,MON_DATA_SPEED)<=SGTacticalEffectiveSpeed(f)
                    || 2*low[f]+damageFloor<gBattleMons[f].hp) return PARTY_SIZE;
                continue;
            }''')
change('if (2*spent<hp)', 'if ((spread ? spent+extraSpent : 2*spent)<hp)')
out.write_text(s[:a]+t+s[z:])
