from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='1c369f4becf8f5dee7e7e5d6ece41c8c0b74d1e767576730d33f7c65cbb7a18e';assert not o.exists();s=raw.decode()
# New audited opponent-side spread drop family. Old one-target predicate
# and earlier scope modes retain their exact semantics.
start=s.index('static bool32 SG288DropRange(');end=s.index('\n/* Damaging mitigation:',start)
old=s[start:end];mode=old.replace('static bool32 SG288DropRange(enum BattlerId h,enum BattlerId f,enum Move m,u32 *upper, int *atk, int *spa)','static bool32 SG288DropRangeMode(enum BattlerId h,enum BattlerId f,enum Move m,u32 *upper, int *atk, int *spa,bool32 two)')
a='if (spread && (IsBattlerAlive(f^2) || !(f&1) || !IsBattlerAlive(f)\n        || gBattlersCount!=4 || gAbsentBattlerFlags!=(1u<<(f^2)) || MoveMakesContact(m))) return FALSE;'
b='if (spread && (!(f&1) || !IsBattlerAlive(f) || gBattlersCount!=4 || MoveMakesContact(m)\n        || (two ? (!IsBattlerAlive(f^2) || gAbsentBattlerFlags) : (IsBattlerAlive(f^2) || gAbsentBattlerFlags!=(1u<<(f^2)))))) return FALSE;'
assert mode.count(a)==1;mode=mode.replace(a,b)
s=s[:start]+mode+'''\nstatic bool32 SG288DropRange(enum BattlerId h,enum BattlerId f,enum Move m,u32 *upper,int *atk,int *spa)
{
    return SG288DropRangeMode(h,f,m,upper,atk,spa,FALSE);
}
'''+s[end:]
start=s.index('static bool32 SG331ScopeMode(');end=s.index('\nstatic bool32 SG331Scope(',start)
old=s[start:end];scope=old.replace('scopeMode==2 &&','(scopeMode==2 || scopeMode==4) &&')
for x in ('gBattleMons[b].ability','gBattleMons[b].innates[j]'):
    a='!SG331Quiet(b,h,'+x+')';assert scope.count(a)==1
    scope=scope.replace(a,a+' && !(scopeMode==4 && SG336RQuiet(b,h,'+x+'))')
a='if (gBattleMons[b].statStages[j]!=DEFAULT_STAT_STAGE) return FALSE;'
b='if (gBattleMons[b].statStages[j]!=DEFAULT_STAT_STAGE && !(scopeMode==4 && (b&1) && j==STAT_SPATK && gBattleMons[b].statStages[j]<DEFAULT_STAT_STAGE)) return FALSE;'
assert scope.count(a)==1;scope=scope.replace(a,b)
s=s[:start]+'''/* These traits have no adverse hit, order or drop interaction in the
 * clean special-only family. Friend Guard reduction is not credited. */
static bool32 SG336RQuiet(enum BattlerId b,enum BattlerId h,enum Ability t)
{
    return !(b&1) && (t==ABILITY_HONEY_GATHER || t==ABILITY_AROMA_VEIL
        || t==ABILITY_DAZZLING || t==ABILITY_FRIEND_GUARD || t==ABILITY_SHIELD_DUST
        || t==ABILITY_SWEET_VEIL);
}
'''+scope+s[end:]
a='static bool32 SG331NewSpread(enum BattlerId actor,enum Move move);';assert s.count(a)==1;s=s.replace(a,a+'\nstatic bool32 SG336RSpreadDrop(enum BattlerId actor,enum Move move);')
a='&& !SG331NewSpread(actor,move)';assert s.count(a)==1;s=s.replace(a,a+' && !SG336RSpreadDrop(actor,move)')
a='static u32 SG331MidSpreadDew(';at=s.index(a)
code=r'''/* Native legal opponent-side guaranteed special-offense drop. Admission
 * only: ordinary damage ranking stays authoritative. Never model a drop
 * as critical protection, or assume a partner chooses an attack. */
static bool32 SG336RSpreadDrop(enum BattlerId h,enum Move m)
{
    if (m!=MOVE_STRUGGLE_BUG || !IsOnPlayerSide(h) || !IsBattleMoveSpecial(m)
        || GetMoveTarget(m)!=TARGET_BOTH || GetMoveAccuracy(m)!=100
        || IsSoundMove(m) || MoveIgnoresTypeIfFlyingAndUngrounded(m) || MoveIgnoresProtect(m)
        || !SG331ScopeMode(h,4) || !SG331EnemyScope()) return FALSE;
    bool32 two=SGDoubleLiveMask()==15, useful=FALSE;
    u32 peak[4]={0};
    for (u32 e=1;e<4;e+=2) if (IsBattlerAlive(e)) {
        int atk,spa;u32 hi;
        if (gSpecialStatuses[e].distortedTypeMatchups || !SG288DropRangeMode(h,e,m,&hi,&atk,&spa,two)
            || atk || spa!=1 || !SG274BeforeFoe(h,e,m)) return FALSE;
        useful |= gBattleMons[e].statStages[STAT_SPATK]>MIN_STAT_STAGE;
        enum Type et[3];GetBattlerTypes(e,FALSE,et);
        for (u32 v=0;v<4;v+=2) {
            if (gSpecialStatuses[v].distortedTypeMatchups) return FALSE;
            enum Type vt[3];GetBattlerTypes(v,FALSE,vt);u32 worst=0;
            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(e,j)) {
                enum Move em=gBattleMons[e].moves[j];enum Type t=GetMoveType(em);u32 pw=GetMovePower(em);
                if (SGTacticalMovePower(e,v,em)!=pw || SGTacticalRecoveryEarly(h,e,m,em)) return FALSE;
                u32 atk=SGTacticalEnemyAttack(e,FALSE,gBattleMons[e].spAttack);
                u32 def=SGTacticalStat(v,STAT_SPDEF),power=SGTacticalEnemyPower(e,em,t,pw);
                uq4_12_t mod=SGTacticalTypeModifier(t,vt);
                if (!atk || !def || !power || !mod) return FALSE;
                u32 d=CalculateBaseDamage(power,atk,gBattleMons[e].level,def);
                d=GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?(3*d+1)/2:2*d;
                if (SGTacticalType(et,t)) d=(3*d+1)/2;
                d=(d*(u32)mod+4095)/4096+4;
                worst=max(worst,max(d,SG143DamageRollsMode(e,v,em,et,vt,pw,0,NULL,TRUE,FALSE).high+4));
            }
            if (!worst) return FALSE;
            peak[v]+=worst;
        }
    }
    return useful && peak[0]<gBattleMons[0].hp && peak[2]<gBattleMons[2].hp;
}
'''
s=s[:at]+code+s[at:];o.write_text(s)
