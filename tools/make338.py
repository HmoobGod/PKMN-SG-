from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='f56ddd39672a2364936118f7c599f91735ccbc8c47264b96e7106478b73cb7ce';assert not o.exists();s=raw.decode()
# Mode 2 is an additional strictly contact-certified dual-live drop path.
# All prior callers retain mode 0 or 1 and the old contact prohibition.
a='int *spa,bool32 two)';b='int *spa,u32 two)';assert s.count(a)==1;s=s.replace(a,b)
a='|| gBattlersCount!=4 || MoveMakesContact(m)\n        || (two ?';b='|| gBattlersCount!=4 || (MoveMakesContact(m) && !(two==2 && m==MOVE_BREAKING_SWIPE))\n        || (two ?';assert s.count(a)==1;s=s.replace(a,b)
# Separate contact family anchor, with its own full per-target certificate.
a='static bool32 SG337MixedSpreadDrop(enum BattlerId actor,enum Move move);';assert s.count(a)==1;s=s.replace(a,a+'\nstatic bool32 SG338PhysicalDrop(enum BattlerId actor,enum Move move);')
a='&& !SG337MixedSpreadDrop(actor,move)';assert s.count(a)==1;s=s.replace(a,a+' && !SG338PhysicalDrop(actor,move)')
a='|| GetBattlerMoveTargetType(actor, move) != TARGET_BOTH || MoveMakesContact(move)';b='''|| GetBattlerMoveTargetType(actor, move) != TARGET_BOTH
        || (MoveMakesContact(move)
#if defined(SG129_LAB_SWITCH)
            && !SG338PhysicalDrop(actor,move)
#endif
            )''';assert s.count(a)==1;s=s.replace(a,b)
# Contextually quiet traits: Marvel Scale requires status; Vital Spirit prevents sleep.
# No status, no contact trigger, no boost is credited. Keep prior scope modes.
a=s.index('static bool32 SG331ScopeMode(');b=s.index('\nstatic bool32 SG331Scope(',a);code=s[a:b]
for expr in ('gBattleMons[b].ability','gBattleMons[b].innates[j]'):
 x='!SG331Quiet(b,h,'+expr+')';assert code.count(x)==1;code=code.replace(x,x+' && !(scopeMode==5 && b==h && ('+expr+'==ABILITY_MARVEL_SCALE || '+expr+'==ABILITY_VITAL_SPIRIT))')
x='!(scopeMode==4 && (b&1) && j==STAT_SPATK && gBattleMons[b].statStages[j]<DEFAULT_STAT_STAGE)';y=x+' && !(scopeMode==5 && (b&1) && j==STAT_ATK && gBattleMons[b].statStages[j]<DEFAULT_STAT_STAGE)';assert code.count(x)==1;code=code.replace(x,y);s=s[:a]+code+s[b:]
# Use the same independent full-focus raw critical damage bound. No credit for
# expected Attack drops, no presumed partner move or forced selection.
a=s.index('static bool32 SG337MixedSpreadDrop(enum BattlerId h,enum Move m)');b=s.index('\nstatic u32 SG331MidSpreadDew',a);code=s[a:b].replace('SG337MixedSpreadDrop','SG338PhysicalDrop').replace('m!=MOVE_STRUGGLE_BUG','m!=MOVE_BREAKING_SWIPE').replace('!IsBattleMoveSpecial(m)','!IsBattleMovePhysical(m)').replace('SG331ScopeMode(h,4)','SG331ScopeMode(h,5)').replace('bool32 two=TRUE, useful=FALSE, physicalSeen=FALSE, specialSeen=FALSE;', 'bool32 useful=FALSE, physicalSeen=FALSE;').replace('SG288DropRangeMode(h,e,m,&hi,&atk,&spa,two)','SG288DropRangeMode(h,e,m,&hi,&atk,&spa,2)').replace('|| atk || spa!=1','|| atk!=1 || spa').replace('physicalSeen=TRUE;','physicalSeen=TRUE;\n                    useful |= gBattleMons[e].statStages[STAT_ATK]>MIN_STAT_STAGE;').replace('                    specialSeen=TRUE;\n                    useful |= gBattleMons[e].statStages[STAT_SPATK]>MIN_STAT_STAGE;','').replace('return physicalSeen && specialSeen && useful','return physicalSeen && useful')
assert 'specialSeen' not in code and 'SG288DropRangeMode(h,e,m,&hi,&atk,&spa,2)' in code
s=s[:b]+'\n/* Patch338: contact-certified physical spread drop. */\n'+code+s[b:];o.write_text(s)
