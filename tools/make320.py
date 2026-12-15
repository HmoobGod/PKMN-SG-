from pathlib import Path
import sys,hashlib
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='6c522ca096ed2d4b8a09928d48c131a92a59ec8d8bfe12c5626ae0f9b5a2d238';assert not o.exists()
a=s.index('static bool32 SG319Trait(');b=s.index('static u32 SG276Reserve(',a);f=s[a:b].replace('SG319','SG320')
def rep(x,y):
 global f
 assert f.count(x)==1,x;f=f.replace(x,y)
rep('return SG247KnownTrait(b,a) || ((b&1) && a==ABILITY_STURDY);','''/* Revealed defensive traits only. Earth Eater cannot be triggered
     * by an admitted attack; Rocky Payload cannot modify a non-Rock hit. */
    return SG247KnownTrait(b,a) || ((b&1) && (a==ABILITY_STURDY || a==ABILITY_SOLID_ROCK
        || a==ABILITY_EARTH_EATER || a==ABILITY_ROCKY_PAYLOAD));''')
rep('|| GetMoveStrikeCount(m)>1 || !SG320BurnEffect(m) || MoveIgnoresTargetAbility(m)','''|| GetMoveStrikeCount(m)>1 || !SG320BurnEffect(m) || MoveIgnoresTargetAbility(m)
                    || (GetMoveType(m)==TYPE_ROCK && SGTacticalTrait(b,ABILITY_ROCKY_PAYLOAD))''')
rep('|| SGTacticalTrait(foe, ABILITY_FILTER) || SGTacticalTrait(foe, ABILITY_SOLID_ROCK)','|| SGTacticalTrait(foe, ABILITY_FILTER)')
rep('return SG320SturdyCap(foe,SGTacticalRoll(base, DMG_ROLL_PERCENT_LO,\n        SGTacticalType(types, t) ? UQ_4_12(1.5) : UQ_4_12(1.0), mod,\n        UQ_4_12(1.0), UQ_4_12(1.0)));','''/* Apply native Solid Rock final 0.75 modifier on super-effective
     * reserve hits, plus two HP downward slack for rounding. */
    u32 hit=SGTacticalRoll(base, DMG_ROLL_PERCENT_LO,
        SGTacticalType(types,t)?UQ_4_12(1.5):UQ_4_12(1.0),mod,UQ_4_12(1.0),UQ_4_12(1.0));
    if (mod>=UQ_4_12(2.0) && SGTacticalTrait(foe,ABILITY_SOLID_ROCK))
        hit=(hit*3/4>2)?hit*3/4-2:0;
    return SG320SturdyCap(foe,hit);''')
rep('bool32 burnThreat=FALSE;','bool32 burnThreat=FALSE,defensiveTrait=FALSE;')
rep('struct SGTacticalThreat t=SGTacticalReadThreat(f,ally);if (!t.known) return PARTY_SIZE;','''struct SGTacticalThreat t=SGTacticalReadThreat(f,ally);if (!t.known) return PARTY_SIZE;
        if (SGTacticalTrait(f,ABILITY_SOLID_ROCK) || SGTacticalTrait(f,ABILITY_EARTH_EATER)
            || SGTacticalTrait(f,ABILITY_ROCKY_PAYLOAD)) defensiveTrait=TRUE;''')
rep('if (!IsBattleMoveSpecial(m) || !SG273AttackRange(b,f,m,&lo,&hi) || !SG287ContactSafe(b,f,m)) return PARTY_SIZE;','''if (!IsBattleMoveSpecial(m) || !SG273AttackRange(b,f,m,&lo,&hi) || !SG287ContactSafe(b,f,m)
                    || (GetMoveType(m)==TYPE_GROUND && SGTacticalTrait(f,ABILITY_EARTH_EATER))) return PARTY_SIZE;
                /* Both live damage models include Solid Rock. Extra lower
                 * slack; retain the unmodified upper for direct-KO veto. */
                enum Type vt[3];GetBattlerTypes(f,FALSE,vt);
                if (SGTacticalTrait(f,ABILITY_SOLID_ROCK) && SGTacticalTypeModifier(GetMoveType(m),vt)>=UQ_4_12(2.0))
                    lo=lo>2?lo-2:0;''')
rep('if (!burnThreat || !unavoidable || !allyLow[1] || !allyLow[3]','if (!defensiveTrait || !burnThreat || !unavoidable || !allyLow[1] || !allyLow[3]')
# A reserve's unmodeled available Ground move against a revealed absorber could
# invalidate future damage/HP budgets even if a different move is preferable.
rep('enum Move m=GetMonData(mon,MON_DATA_MOVE1+j);\n                if (SG129Plain(m)', '''enum Move m=GetMonData(mon,MON_DATA_MOVE1+j);
                if (GetMoveType(m)==TYPE_GROUND && SGTacticalTrait(f,ABILITY_EARTH_EATER)) allowed=FALSE;
                if (SG129Plain(m)''')
# Check all positive PP Ground moves including those with fewer than 3 PP.
rep('u32 hit=0;\n            for (u32 j=0;j<MAX_MON_MOVES;j++) if (GetMonData(mon,MON_DATA_PP1+j)>=3)','''u32 hit=0;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (GetMonData(mon,MON_DATA_PP1+j)
                && GetMoveType(GetMonData(mon,MON_DATA_MOVE1+j))==TYPE_GROUND
                && SGTacticalTrait(f,ABILITY_EARTH_EATER)) allowed=FALSE;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (GetMonData(mon,MON_DATA_PP1+j)>=3)''')
# Native Thick Fat halves the incoming attacking stat for Fire/Ice before
# base damage. Only credit a known, unlocked trait on a nonweak reserve;
# retain the pessimistic 4x base pressure and Ice Scales budget outside it.
pa=s.index('static u32 SG276Pressure(struct Pokemon *mon,const enum Type types[3],enum BattlerId f)\n{');pb=s.index('/* A reserve count',pa);pressure=s[pa:pb].replace('SG276Pressure(', 'SG320ReservePressure(')
needle='        u32 d=4*min(CalculateBaseDamage(pw,atk,gBattleMons[f].level,def),65535);'
assert pressure.count(needle)==1
pressure=pressure.replace(needle,'''        if ((t==TYPE_FIRE || t==TYPE_ICE) && !phys
            && mod<=UQ_4_12(1.0) && MonHasTrait(mon,ABILITY_THICK_FAT))
            atk=(atk+1)/2;
        u32 d=4*min(CalculateBaseDamage(pw,atk,gBattleMons[f].level,def),65535);''')
rep('u32 pressure=SG276Pressure(mon,types,f);','u32 pressure=SG320ReservePressure(mon,types,f);')
s=s[:b]+pressure+f+s[b:]
old='slot=SG318EmergencyReserve(b);return slot<PARTY_SIZE?slot:SG319OpeningReserve(b);';assert s.count(old)==1
s=s.replace(old,'''slot=SG318EmergencyReserve(b);if (slot<PARTY_SIZE) return slot;
    slot=SG319OpeningReserve(b);return slot<PARTY_SIZE?slot:SG320OpeningReserve(b);''');o.write_text(s)
