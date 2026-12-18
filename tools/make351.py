"""Keep safe draining recovery available to the last active ally in doubles."""
import hashlib, sys
from pathlib import Path
parent,out=map(Path,sys.argv[1:])
assert hashlib.sha256(parent.read_bytes()).hexdigest()=='894c5a1470f8656c5b8acb37adb5649bceb986c5181e31f2c31046ec778c6a44'
s=parent.read_text()
a=s.index('static bool32 SG331ScopeMode(');b=s.index('static bool32 SG331Scope(',a)
t=s[a:b]
t=t.replace('    if (gBattlersCount!=4 || !IsBattlerAlive(0) || !IsBattlerAlive(2)', '''    bool32 loneAlly=scopeMode==12;
    if (loneAlly) scopeMode=8;
    if (gBattlersCount!=4 || (loneAlly ? (!IsBattlerAlive(h) || IsBattlerAlive(h^2))
                                      : (!IsBattlerAlive(0) || !IsBattlerAlive(2)))''')
t=t.replace('!SGDoubleScope(0) || !SGDoubleScope(2)','!SGDoubleScope(h) || (!loneAlly && !SGDoubleScope(h^2))')
t=t.replace('if (!(b&1) ||', 'if ((!(b&1) && (!loneAlly || b!=(h^2))) ||')
s=s[:a]+t+s[b:]
a=s.index('static bool32 SG341DrainMode(enum BattlerId h,enum BattlerId target,enum Move m,bool32 midIce)\n{');b=s.index('\n#endif',a)
t=s[a:b]
def change(old,new):
    global t
    assert t.count(old)==1,old
    t=t.replace(old,new)
change('bool32 cleanup=live!=15;', '''enum BattlerId a=h^2;
    bool32 loneAlly=midIce && !physical && !contact && !IsBattlerAlive(a);
    u8 absentAlly=loneAlly?(1u<<a):0;
    if (loneAlly && (!(gAbsentBattlerFlags&absentAlly) || gBattleMons[a].hp)) return FALSE;
    bool32 cleanup=(live|(u8)absentAlly)!=15;''')
change('live!=(5u|(1u<<target)) || gAbsentBattlerFlags!=(1u<<(target^2))','(live|absentAlly)!=(5u|(1u<<target)) || gAbsentBattlerFlags!=(absentAlly|(1u<<(target^2)))')
change('} else if (gAbsentBattlerFlags) return FALSE;','} else if (gAbsentBattlerFlags!=absentAlly) return FALSE;')
change('!SG331ScopeMode(h,physical?10:contact?9:midIce?8:7)','!SG331ScopeMode(h,loneAlly?12:physical?10:contact?9:midIce?8:7)')
change('    enum BattlerId a=h^2;\n    /* Previously', '    /* Previously')
change('!SG342Plain(h,gLastResultingMoves[h],FALSE,contact,physical)',
       '(!(loneAlly && gLastResultingMoves[h]==m) && !SG342Plain(h,gLastResultingMoves[h],FALSE,contact,physical))')
change('|| !SG326Plain(a,gLastResultingMoves[a],TRUE)\n        || gLastMoves[a]!=gLastResultingMoves[a]',
       '|| (!loneAlly && (!SG326Plain(a,gLastResultingMoves[a],TRUE)\n                         || gLastMoves[a]!=gLastResultingMoves[a]))')
change('for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(a,j))',
       'for (u32 j=0;!loneAlly && j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(a,j))')
change('if (!ordinary || !partner)', 'if (!ordinary || (!loneAlly && !partner))')
change('if (gSpecialStatuses[v].distortedTypeMatchups)', 'if (loneAlly && v==a) continue;\n            if (gSpecialStatuses[v].distortedTypeMatchups)')
change('return peak[0]<gBattleMons[0].hp && peak[2]<gBattleMons[2].hp;', 'return peak[h]<gBattleMons[h].hp && (loneAlly || peak[a]<gBattleMons[a].hp);')
out.write_text(s[:a]+t+s[b:])
