from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='596fb74e25a3b86d81d7d5d1307f070a55d34a5db0a56c337c088b9ee99a577f';assert not o.exists()
a=s.index('static u32 SG308ResistantCompare(enum BattlerId actor, u32 mode)');b=s.index('static u32 SG276Reserve(enum BattlerId b)',a);f=s[a:b]
def rep(x,y):
 global f
 assert f.count(x)==1,x;f=f.replace(x,y)
rep('bool32 screenMode=mode==2?(m==MOVE_LIGHT_SCREEN || m==MOVE_REFLECT):mode;','''bool32 healMode=mode==3;
        bool32 screenMode=mode==2?(m==MOVE_LIGHT_SCREEN || m==MOVE_REFLECT):mode==1;
        if (healMode && m==MOVE_LIFE_DEW && (gBattleMons[actor].volatiles.healBlock
            || gBattleMons[ally].volatiles.healBlock)) return PARTY_SIZE;''')
rep('screenMode && (m==MOVE_LIGHT_SCREEN || m==MOVE_REFLECT)?actor:f','((screenMode && (m==MOVE_LIGHT_SCREEN || m==MOVE_REFLECT)) || (healMode && m==MOVE_LIFE_DEW))?actor:f')
rep('if (a.role!=(screenMode?SG273_SCREEN:SG273_DROP)) return PARTY_SIZE;','''if (healMode ? (m!=MOVE_LIFE_DEW || a.role!=SG273_HEAL) : (a.role!=(screenMode?SG273_SCREEN:SG273_DROP))) return PARTY_SIZE;''')
rep('if ((!screenMode && !steps) || (screenMode && ((m==MOVE_REFLECT)!=phys))','if ((!healMode && !screenMode && !steps) || (screenMode && ((m==MOVE_REFLECT)!=phys))')
rep('u32 lowered=screenMode?SGTacticalStat','u32 lowered=(healMode || screenMode)?SGTacticalStat')
rep('if (!floor || floor==65535) return PARTY_SIZE;','''if (!floor || floor==65535) return PARTY_SIZE;
                /* Count both HP gains against the conditional exposure.
                 * Overestimate possible heal by rounding each quarter up;
                 * cap at missing HP. No credit for extra recovery after
                 * this turn, opponent targeting or an unobserved action. */
                if (healMode)
                {
                    u32 heal=0;
                    for (u32 v=0;v<4;v+=2)
                        heal+=min(gBattleMons[v].maxHP-gBattleMons[v].hp,(gBattleMons[v].maxHP+3)/4);
                    if (floor<=heal) return PARTY_SIZE;
                    floor-=heal;
                }''')
rep('if (!modeled || (mode==2 && support && !movePair))','if (!modeled || ((mode==2 || mode==3) && support && !movePair))')
s=s[:a]+f+s[b:];old='slot=SG308ResistantCompare(b,TRUE);return slot<PARTY_SIZE?slot:SG308ResistantCompare(b,2);';new='''slot=SG308ResistantCompare(b,TRUE);if (slot<PARTY_SIZE) return slot;
    slot=SG308ResistantCompare(b,2);return slot<PARTY_SIZE?slot:SG308ResistantCompare(b,3);''';assert s.count(old)==1;s=s.replace(old,new);o.write_text(s)
