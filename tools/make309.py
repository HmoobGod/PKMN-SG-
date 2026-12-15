from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='134635a3b0a6ec2d6aaf4b05143981100723c749573a43cda711bb79961fd526';assert not o.exists()
a=s.index('static u32 SG129Reserve(enum BattlerId actor)');b=s.index('/* Independent reserve certificate',a);f=s[a:b]
f=f.replace('bestEffective = 0;', 'bestEffective = 0, bestCost = 65535;',1)
old='''|| (ko == bestKO && effective == bestEffective && hp - cost > bestMargin))))
        { best = slot; bestMargin = hp - cost; bestKO = ko; bestEffective = effective; bestResistant=resistantCandidate; }'''
new='''|| (ko == bestKO && effective == bestEffective
                    && ((resistantCandidate && cost < bestCost)
                        || ((!resistantCandidate || cost == bestCost) && hp - cost > bestMargin))))))
        { best = slot; bestMargin = hp - cost; bestKO = ko; bestEffective = effective; bestResistant=resistantCandidate; bestCost=cost; }'''
assert f.count(old)==1;f=f.replace(old,new);f=f.replace('/* A modeled one-hit answer reduces exposure for the partner.', '''/* Patch309 experimental: among two independently certified later
         * resistant reserves with equal offensive answer rank, prefer lower
         * conservative whole-party exposure, not unused HP margin. Both
         * already passed the original survival and offensive gates. Retain
         * legacy ordering for all immune and other switch paths.
         * A modeled one-hit answer reduces exposure for the partner.''',1)
s=s[:a]+f+s[b:];o.write_text(s)
