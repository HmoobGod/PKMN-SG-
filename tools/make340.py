from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=="ceaeb039732302a410a5c419c9fb54e89d80a092c0a966da4ce9a97e94d29795";assert not o.exists();s=raw.decode()
# Reuse the existing proof, with a separate mode limited to the first
# midbattle turn and actual prior successful spread actions by BOTH allies.
# The opening branch is semantically unchanged. No repeated zero-damage move.
a="static bool32 SG339Growl(enum BattlerId h, const struct SGTacticalPlan *prior)";assert s.count(a)==1;s=s.replace(a,"static bool32 SG340GrowlMode(enum BattlerId h, const struct SGTacticalPlan *prior, bool32 mid)")
a="    if (gBattleTurnCounter || SGDoubleLiveMask()!=15 || gAbsentBattlerFlags\n        || !SG331ScopeMode(h,6)";assert s.count(a)==1
s=s.replace(a,"""    if ((mid ? gBattleTurnCounter!=1 : gBattleTurnCounter!=0) || SGDoubleLiveMask()!=15 || gAbsentBattlerFlags
        || !SG331ScopeMode(h,6)""")
a="    u32 peak[4]={0},gain[4]={0};";assert s.count(a)==1
s=s.replace(a,"""    if (mid) {
        for (u32 v=0;v<4;v+=2) {
            enum Move last=gLastMoves[v];
            if (!SG331PlainSpread(v,last) || gLastResultingMoves[v]!=last || !SG253Legal(v,last)) return FALSE;
        }
        /* Require a still-damaged opposing pair. No assumed prior chip. */
        if (gBattleMons[1].hp>=gBattleMons[1].maxHP || gBattleMons[3].hp>=gBattleMons[3].maxHP) return FALSE;
    }
    u32 peak[4]={0},gain[4]={0};""")
a="if (low[a]+3*(low[0]+low[2])<gBattleMons[e].hp) return FALSE;";assert s.count(a)==1
s=s.replace(a,"if (low[a]+(mid?2:3)*(low[0]+low[2])<gBattleMons[e].hp) return FALSE;")
a="&& SG339Growl(battler,prior))";assert s.count(a)==1
s=s.replace(a,"&& (SG340GrowlMode(battler,prior,FALSE) || SG340GrowlMode(battler,prior,TRUE)))")
o.write_text(s)
