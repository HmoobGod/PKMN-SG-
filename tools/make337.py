from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='8b48d30fcf45239cb7833083fa87018fdc60720115d060ac7cb41e37596744d5';assert not o.exists();s=raw.decode()
# Preserve the accepted special-only proof. Mixed physical/special admission
# is a separate fallback, sharing the same scoped traits and drop proof.
a='static bool32 SG336RSpreadDrop(enum BattlerId actor,enum Move move);';assert s.count(a)==1;s=s.replace(a,a+'\nstatic bool32 SG337MixedSpreadDrop(enum BattlerId actor,enum Move move);')
a='&& !SG336RSpreadDrop(actor,move)';assert s.count(a)==1;s=s.replace(a,a+' && !SG337MixedSpreadDrop(actor,move)')
a=s.index('static bool32 SG336RSpreadDrop(enum BattlerId h,enum Move m)');b=s.index('\nstatic u32 SG331MidSpreadDew',a)
code=s[a:b].replace('SG336RSpreadDrop','SG337MixedSpreadDrop')
code=code.replace('|| !SG331ScopeMode(h,4) || !SG331EnemyScope())','|| SGDoubleLiveMask()!=15 || !SG331ScopeMode(h,4))')
code=code.replace('bool32 two=SGDoubleLiveMask()==15, useful=FALSE;', 'bool32 two=TRUE, useful=FALSE, physicalSeen=FALSE, specialSeen=FALSE;')
code=code.replace('        useful |= gBattleMons[e].statStages[STAT_SPATK]>MIN_STAT_STAGE;','')
old='''                if (SGTacticalMovePower(e,v,em)!=pw || SGTacticalRecoveryEarly(h,e,m,em)) return FALSE;
                u32 atk=SGTacticalEnemyAttack(e,FALSE,gBattleMons[e].spAttack);
                u32 def=SGTacticalStat(v,STAT_SPDEF),power=SGTacticalEnemyPower(e,em,t,pw);'''
new='''                bool32 phys=IsBattleMovePhysical(em);
                /* Noncontact, fixed-power, selected attacks only. Preserve the
                 * old special gate. Do not credit a special drop against a
                 * physical move, or any drop against a critical. */
                if (phys) {
                    if (GetMoveEffect(em)!=EFFECT_HIT || GetMoveTarget(em)!=TARGET_SELECTED
                        || GetBattlerMoveTargetType(e,em)!=TARGET_SELECTED || GetMovePriority(em)!=0
                        || MoveMakesContact(em) || IsSoundMove(em) || GetMoveStrikeCount(em)>1
                        || GetMoveAdditionalEffectCount(em) || MoveIgnoresTargetAbility(em)
                        || MoveIgnoresTypeIfFlyingAndUngrounded(em) || MoveIgnoresProtect(em)
                        || IsZMove(em) || IsMaxMove(em) || !SG133StableActiveType(e,em)
                        || t==TYPE_FAIRY || !pw || GetMoveAccuracy(em)!=100) return FALSE;
                    physicalSeen=TRUE;
                } else {
                    if (!SG326Plain(e,em,FALSE)) return FALSE;
                    specialSeen=TRUE;
                    useful |= gBattleMons[e].statStages[STAT_SPATK]>MIN_STAT_STAGE;
                }
                if (SGTacticalRedirectRisk(e,v,em) || SGTacticalMovePower(e,v,em)!=pw
                    || SGTacticalRecoveryEarly(h,e,m,em)) return FALSE;
                u32 atk=SGTacticalEnemyAttack(e,phys,phys?gBattleMons[e].attack:gBattleMons[e].spAttack);
                u32 def=SGTacticalStat(v,phys?STAT_DEF:STAT_SPDEF),power=SGTacticalEnemyPower(e,em,t,pw);'''
assert code.count(old)==1;code=code.replace(old,new).replace('return useful && peak[0]', 'return physicalSeen && specialSeen && useful && peak[0]')
s=s[:b]+'\n/* Patch337: mixed-category full-focus survival, no physical reduction credit. */\n'+code+s[b:];o.write_text(s)
