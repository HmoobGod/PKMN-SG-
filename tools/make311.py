from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='28b6719a1549c5ce9c03f06015e7c53423457b3308aec1c5ab21fe0e0153bc6b';assert not o.exists()
a=s.index('static u32 SG308ResistantCompare(enum BattlerId actor, bool32 screenMode)');b=s.index('static u32 SG276Reserve(enum BattlerId b)',a);f=s[a:b]
def rep(x,y):
 global f
 assert f.count(x)==1,x;f=f.replace(x,y)
rep('bool32 screenMode)','u32 mode)')
rep('if (screenMode && (SGTacticalTrait','if (mode && (SGTacticalTrait')
rep('bool32 pair=FALSE;u32 stayFloor=65535;','bool32 pair=FALSE;u32 stayFloor=65535, supportKinds=0;')
rep('enum Move m=gBattleMons[actor].moves[j];bool32 modeled=FALSE;','''enum Move m=gBattleMons[actor].moves[j];bool32 modeled=FALSE, movePair=FALSE, support=FALSE;
        bool32 screenMode=mode==2?(m==MOVE_LIGHT_SCREEN || m==MOVE_REFLECT):mode;''')
rep('if (a.role!=(screenMode?SG273_SCREEN:SG273_DROP)) return PARTY_SIZE;','if (a.role!=(screenMode?SG273_SCREEN:SG273_DROP)) return PARTY_SIZE;\n            support=TRUE;')
rep('pair=TRUE;enum Type ft[3];','pair=TRUE;movePair=TRUE;supportKinds|=screenMode?2:1;enum Type ft[3];')
rep('if (!modeled) return PARTY_SIZE;','if (!modeled || (mode==2 && support && !movePair)) return PARTY_SIZE;')
rep('if (!pair || stayFloor==65535) return PARTY_SIZE;','''/* Mixed support is admitted only when both kinds have independently
     * certified pairs; take the minimum exposure over all certificates. */
    if (!pair || stayFloor==65535 || (mode==2 && supportKinds!=3)) return PARTY_SIZE;''')
s=s[:a]+f+s[b:];old='slot=SG308ResistantCompare(b,FALSE);return slot<PARTY_SIZE?slot:SG308ResistantCompare(b,TRUE);';new='''slot=SG308ResistantCompare(b,FALSE);if (slot<PARTY_SIZE) return slot;
    slot=SG308ResistantCompare(b,TRUE);return slot<PARTY_SIZE?slot:SG308ResistantCompare(b,2);''';assert s.count(old)==1;s=s.replace(old,new);o.write_text(s)
