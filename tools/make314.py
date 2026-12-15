from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='d0c5b7ce53eeb3397fb9d6220d70e4a865944ba1e05fff9e1516448c0b0fd270';assert not o.exists()
a=s.index('static u32 SG313GuardPair(');b=s.index('/* Patch281:',a);f=s[a:b]
f=f.replace('SG313GuardPair','SG314RedirectPair').replace('SG274_GUARD','SG274_REDIRECT').replace('g->move!=MOVE_PROTECT','g->move!=MOVE_FOLLOW_ME')
f=f.replace('|| SG274SplitDirect(h)) return 0;','|| SG274SplitDirect(h) || gLastMoves[h]==MOVE_FOLLOW_ME\n        || gLastResultingMoves[h]==MOVE_FOLLOW_ME) return 0;')
f=f.replace('u32 cost=(v==h?remaining:2*remaining)+precaution;','''/* All remaining attacks may hit the redirector this turn. Charge
         * it two critical-upper rounds, the protected partner one later
         * round. Both receive the existing unseen replacement precaution. */
        u32 cost=(v==h?2*remaining:remaining)+precaution;''').replace('if (v==h && remaining && 2*remaining+precaution>=hp)','if (v==a && remaining && 2*remaining+precaution>=hp)')
s=s[:b]+'''/* Patch314 experimental: first-use Follow Me and timely partner KO.
 * Same full-current-HP cleanup and critical/legality/bypass guards as313.
 * Count redirected attacks against the helper; never assume later redirection. */\n'''+f+s[b:]
old='u32 score=SG313GuardPair(pair,reserves);';assert s.count(old)==1
a=s.index('            /* Preserve all earlier replacement-aware pairs,');b=s.index('            if (best) goto sg137_selected;',a);block=s[a:b]
assert old in block
s=s[:b]+'''            /* No existing guard pair may be displaced by redirection. */
            if (!best)\n            {\n'''+block.replace('SG313GuardPair','SG314RedirectPair')+'''            }\n'''+s[b:];o.write_text(s)
