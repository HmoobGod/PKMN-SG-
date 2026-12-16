from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='5de307633a4b4f4ee4c7342fd5adcc71d614c4e478949dc6bb6a09ee9bfa5334';assert not o.exists();s=raw.decode()
# The earlier certificates are unchanged. The schedule certificate charges the
# entire KO round as a hit and does not require acting before the nonimmune foe.
# Under the existing quiet, no-reserve scope the only opponent HP trajectory
# credited is ordinary minimum damage from the same legal accurate attack.
a=s.index('static bool32 SG327MixedQuiet(');b=s.index('\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest',a)
code=s[a:b].replace('SG327MixedQuiet','SG328ScheduleQuiet').replace('SG327MixedScope','SG328ScheduleScope').replace('SG327MixedRedirect','SG328ScheduleRedirect')
# These enemy traits have no effect in the existing weather-free scope.
code=code.replace('t==ABILITY_THICK_FAT);','t==ABILITY_THICK_FAT || t==ABILITY_SLUSH_RUSH || t==ABILITY_SNOW_CLOAK);')
old='if (!pressure || !first || rounds>4 || hpp<rounds || app<rounds || oppPP<rounds) return 0;\n    u32 cost=rounds*(peak[1]+peak[3]);'
new='''/* First target must be the only damaging threat. Charge its hit even
     * on the minimum-damage finishing round, then charge every remaining
     * round for the other foe. No speculative KO, flinch or Force Return.
     * Revalidation and exact action receipts remain mandatory. */
    if (!pressure || !first || !peak[f] || peak[f^2] || rounds>6
        || hpp<rounds || app<rounds || oppPP<rounds) return 0;
    u32 cost=first*peak[f]+rounds*peak[f^2];'''
assert code.count(old)==1;code=code.replace(old,new)
# Only admit a genuinely new schedule, not a duplicate of accepted mixed scope.
# Earlier code remains authoritative whenever it certifies a plan.
s=s[:b]+'\n'+code+s[b:]
a=s.index('                u32 score=SG327MixedRedirect(h,f,m,gBattleMons[h^2].pp[j],gBattleMons[h].pp[i]);')
start=s.rindex('        if (!best && SGDoubleLiveMask()==15)',0,a);end=s.index('\n\n    }\nsg137_selected:;',a)
block=s[start:end].replace('SG327MixedRedirect','SG328ScheduleRedirect');assert block.count('SG328ScheduleRedirect')==1
s=s[:end]+'\n'+block+s[end:];o.write_text(s)
