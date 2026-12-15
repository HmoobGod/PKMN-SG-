from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='134635a3b0a6ec2d6aaf4b05143981100723c749573a43cda711bb79961fd526';assert not o.exists()
a=s.index('static u32 SG308ResistantCompare(enum BattlerId actor)');b=s.index('static u32 SG276Reserve(enum BattlerId b)',a);f=s[a:b];f=f.replace('SG308ResistantCompare(enum BattlerId actor)','SG309AlternateResistant(enum BattlerId actor)',1)
old='if (!allowed || !nonzero || cost>=stayFloor || 2*cost>=hp) continue;'
new='''/* Laboratory-only competing preference, not a gameplay promotion.
         * Keep all independent eligibility/legality, pair, order, receipt,
         * immunity, full-HP answer, zero entry and two-round survival gates.
         * The original comparison remains first. A reserve that survives
         * independently but does not win the original cost preference is
         * eligible for a native counterfactual; no species/target/move forced. */
        if (!allowed || !nonzero || cost<stayFloor || 2*cost>=hp) continue;'''
assert f.count(old)==1;f=f.replace(old,new);s=s[:b]+f+s[b:];old='slot=SG306CompetingReserve(b,TRUE);return slot<PARTY_SIZE?slot:SG308ResistantCompare(b);';new='''slot=SG306CompetingReserve(b,TRUE);if (slot<PARTY_SIZE) return slot;
    slot=SG308ResistantCompare(b);return slot<PARTY_SIZE?slot:SG309AlternateResistant(b);''';assert s.count(old)==1;s=s.replace(old,new);o.write_text(s)
