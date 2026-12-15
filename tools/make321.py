from pathlib import Path
import sys,hashlib
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='ea0ab417cd4bff194c77657c0442ed59acf91a9046b63fac3bde1ef1425b788d';assert not o.exists()
a=s.index('static u32 SG320OpeningReserve(');b=s.index('static u32 SG276Reserve(',a);f=s[a:b].replace('SG320OpeningReserve','SG321ThickFatReserve')
def rep(x,y):
 global f
 assert f.count(x)==1,x;f=f.replace(x,y)
rep('bool32 burnThreat=FALSE,defensiveTrait=FALSE;','bool32 burnThreat=FALSE;')
rep('        if (SGTacticalTrait(f,ABILITY_SOLID_ROCK) || SGTacticalTrait(f,ABILITY_EARTH_EATER)\n            || SGTacticalTrait(f,ABILITY_ROCKY_PAYLOAD)) defensiveTrait=TRUE;\n','')
rep('if (!defensiveTrait || !burnThreat || !unavoidable','if (!burnThreat || !unavoidable')
rep('|| !MonHasTrait(mon,ABILITY_ICE_SCALES)) continue;','|| !MonHasTrait(mon,ABILITY_THICK_FAT) || MonHasTrait(mon,ABILITY_ICE_SCALES)) continue;')
rep('&& !SG308QuietResistTrait(GetSpeciesInnate(sp,i)) && GetSpeciesInnate(sp,i)!=ABILITY_WATER_VEIL) quiet=FALSE;','''&& !SG308QuietResistTrait(GetSpeciesInnate(sp,i)) && GetSpeciesInnate(sp,i)!=ABILITY_WATER_VEIL
            && !(GetSpeciesInnate(sp,i)==ABILITY_SNOW_CLOAK && !gBattleWeather)) quiet=FALSE;''')
rep('cost+=(pressure+1)/2+2;','''/* No Ice Scales mitigation: retain the entire conservative
             * per-foe pressure, including the native Thick Fat stat modifier. */
            cost+=pressure+2;''')
s=s[:b]+'''/* Patch321 experimental independent Thick Fat reserve certificate.
 * Existing accepted selectors run first. Fully revealed clean opening,
 * native Thick Fat only, no Ice Scales credit, no weakened old gates.
 * Snow Cloak admitted only in the existing weather-free scope. */\n'''+f+s[b:]
old='slot=SG319OpeningReserve(b);return slot<PARTY_SIZE?slot:SG320OpeningReserve(b);';assert s.count(old)==1
s=s.replace(old,'slot=SG319OpeningReserve(b);if (slot<PARTY_SIZE) return slot;\n    slot=SG320OpeningReserve(b);return slot<PARTY_SIZE?slot:SG321ThickFatReserve(b);');o.write_text(s)
