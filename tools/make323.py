from pathlib import Path
import sys,hashlib
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='833450617b578498f15a1fde8411974dc9933f776cda78cbc05f3f06c481e32d';assert not o.exists()
a=s.index('static bool32 SG319BurnScope(');b=s.index('static u32 SG319ReserveHit(',a);scope=s[a:b].replace('SG319BurnScope','SG323PlainScope').replace('!SG319Known(b)','(!SG318Known(b) && !SG319Known(b))').replace('!SG319BurnEffect(m)','GetMoveAdditionalEffectCount(m)')
a=s.index('static u32 SG319OpeningReserve(');b=s.index('static u32 SG320ReservePressure(',a);f=s[a:b].replace('SG319OpeningReserve','SG323PlainOpeningReserve').replace('SG319BurnScope','SG323PlainScope')
def rep(x,y):
 global f
 assert f.count(x)==1,x;f=f.replace(x,y)
rep('    bool32 burnThreat=FALSE;\n','')
rep('if (GetMoveAdditionalEffectCount(m) && !SG132AdditionalBlock(actor,m) && low>=own) lethal=1;\n            if (GetMoveAdditionalEffectCount(m)) burnThreat=TRUE;', 'if (SGTacticalTypeModifier(GetMoveType(m),ht)>=UQ_4_12(2.0) && !SG132AdditionalBlock(actor,m) && low>=own) lethal=1;')
rep('if (!burnThreat || !unavoidable','if (!unavoidable')
# Explicitly no incoming secondary effects; retain full critical horizon, no burn tick because native plain noncontact attacks cannot inflict it in this scope.
rep('        /* Both independent budgets assume all revealed enemy hits are\n         * critical and each end-turn burn tick occurs. No probability cap. */\n        cost+=SG319BurnTick(GetMonData(mon,MON_DATA_MAX_HP));\n        u32 ac=max(allyNormal,allyCrit)+SG319BurnTick(gBattleMons[ally].maxHP);', '        /* Plain attacks only, no burn or contact-induced status. Charge\n         * the full critical horizon, no favorable future targeting. */\n        u32 ac=max(allyNormal,allyCrit);')
# Poison Point admitted only when all own attacks are noncontact; already enforced by SG273AttackRange and SG287ContactSafe. Exclude reactive traits not accounted by plain incoming/outgoing scope.
rep('!IsBattleMoveSpecial(m) || !SG273AttackRange(b,f,m,&lo,&hi) || !SG287ContactSafe(b,f,m)', '!IsBattleMoveSpecial(m) || MoveMakesContact(m) || GetMoveAdditionalEffectCount(m) || !SG273AttackRange(b,f,m,&lo,&hi) || !SG287ContactSafe(b,f,m)')
# Retain conservative existing burn budget anyway for scope robustness; no numerical burn credit necessary.
rep('u32 ac=max(allyNormal,allyCrit);','cost+=SG319BurnTick(GetMonData(mon,MON_DATA_MAX_HP));\n        u32 ac=max(allyNormal,allyCrit)+SG319BurnTick(gBattleMons[ally].maxHP);')
f=f.replace('Plain attacks only, no burn or contact-induced status. Charge\n         * the full critical horizon, no favorable future targeting.', 'Plain attacks only. Retain even the existing burn precaution,\n         * full critical horizon and no favorable future targeting.')
a=s.index('static u32 SG276Reserve(enum BattlerId b)\n{');s=s[:a]+'/* Patch323 independent plain-special opening fallback, existing selectors first.\n * Explicit no secondary effects; contextual noncontact Poison Point,\n * Keen Eye/Damp from SG318 only; all existing burn/critical budgets retained. */\n'+scope+f+s[a:]
old='slot=SG321ThickFatReserve(b);return slot<PARTY_SIZE?slot:SG322SandReserve(b);';assert s.count(old)==1
s=s.replace(old,'slot=SG321ThickFatReserve(b);if (slot<PARTY_SIZE) return slot;\n    slot=SG322SandReserve(b);return slot<PARTY_SIZE?slot:SG323PlainOpeningReserve(b);');o.write_text(s)
