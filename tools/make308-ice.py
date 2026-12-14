from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='d588711873221fe25bd7ad9398514ced99ebeeafb149931a93d3d57c5e78c56a';assert not o.exists()
a=s.index('static u32 SG306CompetingReserve(enum BattlerId actor, bool32 multi)');b=s.index('static u32 SG276Reserve(enum BattlerId b)',a);f=s[a:b]
f=f.replace('SG306CompetingReserve(enum BattlerId actor, bool32 multi)','SG308ResistantCompare(enum BattlerId actor)',1)
f=f.replace('(multi && !gBattleTurnCounter)','!gBattleTurnCounter').replace('(!multi && count) || ','').replace(' || (multi && count<2)','')
f=f.replace('bool32 pair=FALSE;', '''/* Conditional exposure: if the surviving foe attacks the vulnerable
     * slot, compare the lowest ordinary reduced hit across all admitted
     * suppression pairs with the pessimistic maximum reserve hit.
     * Do not take credit for a particular enemy target. The partner is
     * typing-immune and can independently finish either foe before it acts. */
    bool32 pair=FALSE;u32 stayFloor=65535;''')
f=f.replace('if (certified==needed) pair=TRUE;', '''if (certified==needed)
            {
                pair=TRUE;enum Type ft[3];GetBattlerTypes(f,FALSE,ft);
                u32 floor=65535;
                for (u32 k=0;k<MAX_MON_MOVES;k++) if (SGTacticalEnemyMoveAvailable(f,k))
                {
                    enum Move em=gBattleMons[f].moves[k];bool32 phys=IsBattleMovePhysical(em);
                    int steps=phys?a.atk:a.spa;
                    if (!steps || !SG274BeforeFoe(actor,f,m)) return PARTY_SIZE;
                    u32 lowered=SGTacticalLoweredOffense(f,phys?STAT_ATK:STAT_SPATK,steps),pw=GetMovePower(em);
                    if (!lowered || !pw || SGTacticalTrait(f,ABILITY_TINTED_LENS)
                        || SGTacticalTrait(f,ABILITY_ADAPTABILITY) || SGTacticalTrait(f,ABILITY_STAKEOUT)) return PARTY_SIZE;
                    u32 lo=min(SGTacticalDamageRangePowerAttack(f,actor,em,ft,ht,pw,lowered).low,
                        SG143DamageRollsMode(f,actor,em,ft,ht,pw,lowered,NULL,FALSE,FALSE).low);
                    floor=min(floor,lo);
                }
                if (!floor || floor==65535) return PARTY_SIZE;
                stayFloor=min(stayFloor,floor);
            }''')
f=f.replace('if (!pair) return PARTY_SIZE;','if (!pair || stayFloor==65535) return PARTY_SIZE;')
f=f.replace('u32 best=PARTY_SIZE,bestHP=0;', 'u32 best=PARTY_SIZE,bestHP=0,bestCost=65535;')
f=f.replace('SG305QuietReserveTrait(', 'SG308QuietResistTrait(')
f=f.replace('u32 entry=0;if (!SG135EntryCost(mon,types,&entry) || entry || !SG303LateReserve(mon,actor,types)) continue;', '''u32 entry=0;if (!SG135EntryCost(mon,types,&entry) || entry) continue;
        u32 cost=0;bool32 allowed=TRUE,nonzero=FALSE;
        for (u32 f=1;f<4;f+=2)
        {
            if (SGTacticalTrait(f,ABILITY_TINTED_LENS) || SGTacticalTrait(f,ABILITY_ADAPTABILITY)
                || SGTacticalTrait(f,ABILITY_STAKEOUT)) allowed=FALSE;
            for (u32 k=0;k<MAX_MON_MOVES;k++) if (SGTacticalEnemyMoveAvailable(f,k))
            {
                enum Move em=gBattleMons[f].moves[k];uq4_12_t mod=SGTacticalTypeModifier(GetMoveType(em),types);
                if (mod>UQ_4_12(0.5) || IsSoundMove(em)) allowed=FALSE;
                if (mod) nonzero=TRUE;
            }
            u32 pressure=SG276Pressure(mon,types,f);
            bool32 specialOnly=TRUE;
            for (u32 k=0;k<MAX_MON_MOVES;k++) if (SGTacticalEnemyMoveAvailable(f,k))
            {
                enum Move em=gBattleMons[f].moves[k];
                if (!IsBattleMoveSpecial(em) || MoveIgnoresTargetAbility(em)) specialOnly=FALSE;
            }
            /* Native damage modifier halves special damage for an active
             * Ice Scales trait. No neutralizing/bypass/weather/entry effect
             * is permitted by the existing scope. Keep extra rounding slack. */
            if (specialOnly && pressure<65535 && MonHasTrait(mon,ABILITY_ICE_SCALES)) pressure=(pressure+1)/2+2;
            cost=max(cost,pressure);
        }
        if (!allowed || !nonzero || cost>=stayFloor || 2*cost>=hp) continue;''')
f=f.replace('if (best==PARTY_SIZE || hp>bestHP) {best=slot;bestHP=hp;}','if (best==PARTY_SIZE || cost<bestCost || (cost==bestCost && hp>bestHP)) {best=slot;bestHP=hp;bestCost=cost;}')
header='''/* Patch308 experimental separate late resistant comparison. All original
 * immune and other certified switches remain first. Quiet contextual
 * traits: no weather or sound attacks in this scope; defensive Ice Scales
 * and Thick Fat receive no unverified damage credit; Ice Scales is modeled only for all-special\n * attacks with no ability bypass. The earlier 4x base bound remains. */
static bool32 SG308QuietResistTrait(enum Ability a)
{
    return SG305QuietReserveTrait(a) || a==ABILITY_SOUNDPROOF || a==ABILITY_SLUSH_RUSH
        || a==ABILITY_THICK_FAT || a==ABILITY_ICE_SCALES;
}
'''
s=s[:b]+header+f+s[b:];s=s.replace('slot=SG306CompetingReserve(b,FALSE);return slot<PARTY_SIZE?slot:SG306CompetingReserve(b,TRUE);','''slot=SG306CompetingReserve(b,FALSE);if (slot<PARTY_SIZE) return slot;
    slot=SG306CompetingReserve(b,TRUE);return slot<PARTY_SIZE?slot:SG308ResistantCompare(b);''',1);o.write_text(s)
