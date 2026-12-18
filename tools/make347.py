from pathlib import Path
import sys,hashlib
parent,out=map(Path,sys.argv[1:])
assert hashlib.sha256(parent.read_bytes()).hexdigest()=='68d2999ff0f4bcc37bf65d5a9f26b44270e74df512f82aee5bc73a04f929ff81'
s=parent.read_text();a=s.index('static u32 SG346Cover(');b=s.index('static u32 SG276Reserve(',a);t=s[a:b]
def change(x,y):
 global t
 assert t.count(x)==1,x
 t=t.replace(x,y)
change('if (!gBattleTurnCounter || SGDoubleLiveMask()!=15 || gAbsentBattlerFlags','''u32 live=SGDoubleLiveMask();
    bool32 lastFoe=live==7 || live==13;
    if (!gBattleTurnCounter || (lastFoe ? gAbsentBattlerFlags!=(15^live) : (live!=15 || gAbsentBattlerFlags))''')
change('if (!SG346Quiet(gBattleMons[b].ability))','if (!IsBattlerAlive(b)) continue;\n        if (!SG346Quiet(gBattleMons[b].ability))')
change('!SG346Quiet(gBattleMons[b].innates[i])','!SG346Quiet(gBattleMons[b].innates[i]) && !(lastFoe && (b&1) && gBattleMons[b].innates[i]==ABILITY_ICE_SCALES)')
change('enum Type ft[3];','if (!IsBattlerAlive(f)) continue;\n        enum Type ft[3];')
change('!SG274BeforeFoe(a,f,support)','(!lastFoe && !SG274BeforeFoe(a,f,support))')
change('low[f]-=2;', '''low[f]-=2;
        if (lastFoe && SGTacticalTrait(f,ABILITY_ICE_SCALES)) low[f]/=2;''')
change('!danger || !finish || 2*cost','!danger || (!lastFoe && !finish) || (lastFoe && finish) || (lastFoe?3:2)*cost')
change('spent+=SG346WaterCost','if (!IsBattlerAlive(f)) continue;\n            spent+=SG346WaterCost')
change('if (damage<=2 || damage-2+low[f]<gBattleMons[f].hp)', '''if (lastFoe && SGTacticalTrait(f,ABILITY_ICE_SCALES)) damage/=2;
            /* Entry consumes an action. Allow two later joint attacks,
             * charging three critical hits against each continuing ally. */
            if (damage<=2 || (lastFoe?2:1)*(damage-2+low[f])<gBattleMons[f].hp)''')
change('if (2*spent<hp)','if ((lastFoe?3:2)*spent<hp)')
change('SGTacticalTypeModifier(TYPE_WATER,ht)<=4096','SGTacticalTypeModifier(TYPE_WATER,ht)<(lastFoe?4096:4097)')
change('if (lastFoe && SGTacticalTrait(f,ABILITY_ICE_SCALES)) low[f]/=2;', 'if (lastFoe && SGTacticalTrait(f,ABILITY_ICE_SCALES)) {low[f]/=2; high=(high+1)/2+2;}')
change('(lastFoe?3:2)*cost','2*cost')
change('(lastFoe?3:2)*spent','2*spent')
change('(lastFoe?2:1)*(damage-2+low[f])','damage-2+low[f]+(lastFoe?low[f]:0)')
change('Allow two later joint attacks,','Count the partner on entry and one later joint attack,')
change('charging three critical hits','charging two critical hits')
s=s[:a]+t+s[b:];s=s.replace('!(scopeMode==11 && SG346Quiet(gBattleMons[b].innates[j]))','!(scopeMode==11 && (SG346Quiet(gBattleMons[b].innates[j]) || ((b&1) && SGDoubleLiveMask()!=15 && gBattleMons[b].innates[j]==ABILITY_ICE_SCALES)))')
out.write_text(s)
