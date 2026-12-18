"""Expand the clean contact drain proof to physical moves."""
from pathlib import Path
import hashlib,sys
src,out=map(Path,sys.argv[1:])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='db426395542f59a2db15f21735e92b56cfcea649e944b93ebf70a1381be9a68c'
s=src.read_text()
def edit(k,v):
 global s
 assert s.count(k)==1,k
 s=s.replace(k,v)
# Keep the old attack and range callers strictly noncontact.
for name,args,end in [('SG253Attack','enum BattlerId b, enum BattlerId f, enum Move m','SG253SelfHeal'),('SG273AttackRange','enum BattlerId b, enum BattlerId f, enum Move m, u32 *low, u32 *high','SG273ActionRead')]:
 k='static bool32 '+name+'('+args+')'
 edit(k,k.replace(name,name+'Mode')[:-1]+', bool32 contact)')
 key='static bool32 '+end+'('
 edit(key,k+'\n{\n    return '+name+'Mode(b,f,m,'+('low,high,' if 'Range' in name else '')+'FALSE);\n}\n'+key)
a=s.index('static bool32 SG253AttackMode('); b=s.index('static bool32 SG253Attack(',a); edit(s[a:b],s[a:b].replace('!MoveMakesContact(m)','MoveMakesContact(m)==contact'))
edit('if (!SG253Attack(b,f,m) || GetMoveAdditionalEffectCount(m)) return FALSE;', 'if (!SG253AttackMode(b,f,m,contact) || GetMoveAdditionalEffectCount(m)) return FALSE;')
k='static bool32 SG342Plain(enum BattlerId b,enum Move m,bool32 spread,bool32 fairy)'
edit(k,k[:-1]+',bool32 physical)')
edit('m<MOVES_COUNT && IsBattleMoveSpecial(m)\n        && GetMoveEffect(m)==EFFECT_HIT && (target==TARGET_SELECTED || (spread && target==TARGET_BOTH))','m<MOVES_COUNT && (physical ? IsBattleMovePhysical(m) : IsBattleMoveSpecial(m))\n        && GetMoveEffect(m)==EFFECT_HIT && (target==TARGET_SELECTED || (spread && target==TARGET_BOTH))')
edit('!MoveMakesContact(m) && !IsSoundMove(m) && (fairy','MoveMakesContact(m)==physical && !IsSoundMove(m) && (fairy')
edit('SG342Plain(b,m,spread,FALSE)','SG342Plain(b,m,spread,FALSE,FALSE)')
k='static bool32 SG331ScopeMode(enum BattlerId h,u32 scopeMode)'
edit(k,'''/* No terrain, weather, held items, status or secondary effects.
 * Sharpness is safe only because slicing alternatives are checked below.
 * No Sturdy, immunity or damage reduction credit in critical survival. */
static bool32 SG343PhysicalQuiet(enum Ability t)
{
    switch (t) {
    case ABILITY_OVERGROW: case ABILITY_SHARPNESS: case ABILITY_SOUNDPROOF:
    case ABILITY_MIMICRY: case ABILITY_SYNCHRONIZE: case ABILITY_MAGIC_GUARD:
    case ABILITY_SWIFT_SWIM: case ABILITY_STURDY: case ABILITY_BLAZE:
    case ABILITY_FLAME_BODY: return TRUE;
    default: return FALSE;
    }
}
'''+k)
for t in ['gBattleMons[b].ability','gBattleMons[b].innates[j]']:
 k=f'!(scopeMode==9 && (SG336RQuiet(b,h,{t}) || ((b&1) && {t}==ABILITY_ICE_SCALES)))'
 edit(k,k+f' && !(scopeMode==10 && ((b==h && SG343PhysicalQuiet({t})) || ((b&1) && {t}==ABILITY_ICE_SCALES)))')
edit('bool32 contact=MoveMakesContact(m);\n    /* Clean','bool32 contact=MoveMakesContact(m), physical=IsBattleMovePhysical(m);\n    /* Clean')
edit('''if (!gBattleTurnCounter || GetMoveAbsorbPercentage(m)!=75
            || GetMoveType(m)!=TYPE_FAIRY || !IsOnPlayerSide(h)
            || midIce!=SGTacticalTrait(1,ABILITY_ICE_SCALES)
            || midIce!=SGTacticalTrait(3,ABILITY_ICE_SCALES)) return FALSE;''','''if (!gBattleTurnCounter || !IsOnPlayerSide(h)) return FALSE;
        /* Ice Scales never halves physical damage. Keep this path out
         * of the special-only range correction in the shared ranker. */
        if (physical) {
            if (midIce || GetMoveAbsorbPercentage(m)!=50 || GetMoveCriticalHitStage(m)
                || (GetMoveType(m)!=TYPE_FIGHTING && GetMoveType(m)!=TYPE_BUG)) return FALSE;
        } else if (GetMoveAbsorbPercentage(m)!=75 || GetMoveType(m)!=TYPE_FAIRY
            || midIce!=SGTacticalTrait(1,ABILITY_ICE_SCALES)
            || midIce!=SGTacticalTrait(3,ABILITY_ICE_SCALES)) return FALSE;''')
edit('b==h ? !SG336RQuiet(b,h,t)','b==h ? !(physical?SG343PhysicalQuiet(t):SG336RQuiet(b,h,t))')
edit('gAbsentBattlerFlags || GetMoveEffect(m)!=EFFECT_ABSORB || !IsBattleMoveSpecial(m)','gAbsentBattlerFlags || GetMoveEffect(m)!=EFFECT_ABSORB || (!(physical && contact) && !IsBattleMoveSpecial(m))')
edit('SG331ScopeMode(h,contact?9:midIce?8:7)','SG331ScopeMode(h,physical?10:contact?9:midIce?8:7)')
edit('SG342Plain(h,gLastResultingMoves[h],FALSE,contact)','SG342Plain(h,gLastResultingMoves[h],FALSE,contact,physical)')
edit('u32 off=SGTacticalStat(h,STAT_SPATK),def=SGTacticalStat(e,STAT_SPDEF);','u32 off=SGTacticalStat(h,physical?STAT_ATK:STAT_SPATK),def=SGTacticalStat(e,physical?STAT_DEF:STAT_SPDEF);')
edit('''!SG342Plain(h,o,FALSE,contact) || GetMoveType(o)!=GetMoveType(m)
                || !SG273AttackRange(h,e,o,&l,&u)''','''!SG342Plain(h,o,FALSE,contact,physical)
                || (physical ? (GetMoveType(o)!=TYPE_NORMAL || GetMoveCriticalHitStage(o)
                    || SG132AdditionalBlock(e,o) || IsWindMove(o)) : GetMoveType(o)!=GetMoveType(m))
                || !SG273AttackRangeMode(h,e,o,&l,&u,physical)''')
edit('(!contact && IsWindMove(o)) || IsSlicingMove(o) || GetMovePower(o)>=GetMovePower(m)','(!contact && IsWindMove(o)) || (IsSlicingMove(o) && (!physical || SGTacticalTrait(h,ABILITY_SHARPNESS))) || GetMovePower(o)>=GetMovePower(m)')
edit('u32 d=CalculateBaseDamage(pw,SGTacticalStat(a,STAT_SPATK),gBattleMons[a].level,def);','u32 d=CalculateBaseDamage(pw,SGTacticalStat(a,STAT_SPATK),gBattleMons[a].level,SGTacticalStat(e,STAT_SPDEF));')
k='''            /* Only a strictly earlier drain can precede a lethal partner hit. */'''
edit(k,'''            /* A fast spread partner already threatens a joint finish.
             * Spend scarce contact-drain PP here only for a guaranteed
             * independent knockout and at least half the capped recovery.
             * A slower partner cannot secure that pre-response finish. */
            if (physical && e==target && GetMoveTarget(o)==TARGET_BOTH && SG274BeforeFoe(a,e,o)
                && (low<gBattleMons[e].hp
                    || 4u*(gBattleMons[h].maxHP-gBattleMons[h].hp)<gBattleMons[e].hp))
                return FALSE;
'''+k)
out.write_text(s)
