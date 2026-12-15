from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='134635a3b0a6ec2d6aaf4b05143981100723c749573a43cda711bb79961fd526';assert not o.exists()
a=s.index('static u32 SG308ResistantCompare(enum BattlerId actor)');b=s.index('static u32 SG276Reserve(enum BattlerId b)',a);f=s[a:b]
def replace(old,new):
 global f
 assert f.count(old)==1,old;f=f.replace(old,new)
replace('SG308ResistantCompare(enum BattlerId actor)','SG308ResistantCompare(enum BattlerId actor, bool32 screenMode)')
replace('bool32 pair=FALSE;u32 stayFloor=65535;','''/* Screen comparison is a separate fallback after all original selectors.
     * The existing pair certificate is mandatory. Lower-bound exposure is
     * conditional on a hit to the vulnerable slot; the partner is immune.
     * Do not overstate a screen's cost when other defensive modifiers apply. */
    if (screenMode && (SGTacticalTrait(actor,ABILITY_ICE_SCALES)
        || SGTacticalTrait(actor,ABILITY_THICK_FAT))) return PARTY_SIZE;
    bool32 pair=FALSE;u32 stayFloor=65535;''')
replace('''if (!SG273ActionRead(actor,m,f,&a,FALSE)) continue;
            modeled=TRUE;
            if (a.role==SG273_ATTACK) continue;
            if (a.role!=SG273_DROP) return PARTY_SIZE;''','''if (!SG273ActionRead(actor,m,screenMode && (m==MOVE_LIGHT_SCREEN || m==MOVE_REFLECT)?actor:f,&a,FALSE)) continue;
            modeled=TRUE;
            if (a.role==SG273_ATTACK) continue;
            if (a.role!=(screenMode?SG273_SCREEN:SG273_DROP)) return PARTY_SIZE;''')
replace('''if (!steps || !SG274BeforeFoe(actor,f,m)) return PARTY_SIZE;
                    u32 lowered=SGTacticalLoweredOffense(f,phys?STAT_ATK:STAT_SPATK,steps),pw=GetMovePower(em);''','''if ((!screenMode && !steps) || (screenMode && ((m==MOVE_REFLECT)!=phys))
                        || !SG274BeforeFoe(actor,f,m)) return PARTY_SIZE;
                    u32 lowered=screenMode?SGTacticalStat(f,phys?STAT_ATK:STAT_SPATK):SGTacticalLoweredOffense(f,phys?STAT_ATK:STAT_SPATK,steps),pw=GetMovePower(em);''')
replace('''floor=min(floor,lo);''','''/* Native doubles screen scales ordinary damage by 2/3; use
                     * half the smaller unscreened model minus rounding slack,
                     * and the explicit screen-aware roll model if lower. */
                    if (screenMode)
                        lo=min(lo>4?lo/2-2:0,SG143DamageRollsMode(f,actor,em,ft,ht,pw,0,NULL,FALSE,TRUE).low);
                    floor=min(floor,lo);''')
s=s[:a]+f+s[b:];old='slot=SG306CompetingReserve(b,TRUE);return slot<PARTY_SIZE?slot:SG308ResistantCompare(b);';new='''slot=SG306CompetingReserve(b,TRUE);if (slot<PARTY_SIZE) return slot;
    slot=SG308ResistantCompare(b,FALSE);return slot<PARTY_SIZE?slot:SG308ResistantCompare(b,TRUE);''';assert s.count(old)==1;s=s.replace(old,new);o.write_text(s)
