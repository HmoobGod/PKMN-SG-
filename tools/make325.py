from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='10b58910e02a134a94f6ba0367da14b1900af91206841e054aba0cbfd022cd13';assert not o.exists();s=raw.decode()
# Derive a separate, restricted special-Psychic immunity fallback directly
# from the accepted dual-threat matcher. Earlier selectors are untouched.
a=s.index('static bool32 SG324MoveFamily(');z=s.index('static u32 SG276Reserve(',a)
b=s[a:z].replace('SG324','SG325').replace('Ghost','Dark').replace('TYPE_GHOST','TYPE_DARK')
b=b.replace('return IsBattleMovePhysical(m) && (t==TYPE_NORMAL || t==TYPE_FIGHTING);','return IsBattleMoveSpecial(m) && t==TYPE_PSYCHIC;')
a1=b.index('    if (SG323Trait(a)');z1=b.index('\n}',a1)
b=b[:a1]+'''    if (SG324Trait(a,owned) || a==ABILITY_MAGIC_GUARD || a==ABILITY_TELEPATHY
        || a==ABILITY_FOREWARN || a==ABILITY_INSOMNIA || a==ABILITY_EARLY_BIRD) return TRUE;
    /* Stakeout has no opponent entry to trigger on: the enclosing clean
     * two-foe scope excludes opposing reserves. No damage bonus credited. */
    return owned && a==ABILITY_STAKEOUT;'''+b[z1:]
b=b.replace('e->moveEffect==MOVE_EFFECT_PARALYSIS','e->moveEffect==MOVE_EFFECT_SP_DEF_MINUS_1')
b=b.replace('|| !IsBattleMovePhysical(m) || !MoveMakesContact(m)','|| !IsBattleMoveSpecial(m) || MoveMakesContact(m)')
# Allow ordinary target-only flinch as a beneficial but uncredited secondary.
# Do not use a flinch to reduce threat or extend PP horizon. All other
# legality/accuracy/target/quiet-trait checks remain in force.
anchor='static bool32 SG325DarkScope(void)'
extra=r'''static bool32 SG325CleanupEffect(enum Move m)
{
    u32 n=GetMoveAdditionalEffectCount(m);
    if (!n) return TRUE;
    if (n!=1) return FALSE;
    const struct AdditionalEffect *e=GetMoveAdditionalEffectById(m,0);
    return !e->self && !e->preAttackEffect && !e->onChargeTurnOnly
        && !e->onlyIfTargetRaisedStats && e->moveEffect==MOVE_EFFECT_FLINCH;
}
static bool32 SG325AttackRange(enum BattlerId b,enum BattlerId f,enum Move m,u32 *low,u32 *high)
{
    if (!SG253Attack(b,f,m) || !SG325CleanupEffect(m)) return FALSE;
    enum Type bt[3],ft[3];GetBattlerTypes(b,FALSE,bt);GetBattlerTypes(f,FALSE,ft);
    u32 pw=SGTacticalMovePower(b,f,m);
    if (!pw || pw!=GetMovePower(m)) return FALSE;
    struct SGTacticalRange r=SG143DamageRollsMode(b,f,m,bt,ft,pw,0,NULL,FALSE,FALSE);
    struct SGTacticalRange p=SGTacticalPlainRange(b,f,m,bt);
    *low=min(r.low,p.low);*high=max(r.high,p.high);
    return *low!=0;
}
'''
assert b.count(anchor)==1;b=b.replace(anchor,extra+anchor)
b=b.replace('SG273AttackRange(b,f,m,&lo,&hi)','SG325AttackRange(b,f,m,&lo,&hi)')
b=b.replace('|| GetMoveAdditionalEffectCount(m) || MoveIgnoresTargetAbility(m)','|| !SG325CleanupEffect(m) || MoveIgnoresTargetAbility(m)').replace('&& !GetMoveAdditionalEffectCount(m) && !MoveIgnoresTargetAbility(m)','&& SG325CleanupEffect(m) && !MoveIgnoresTargetAbility(m)')
# The native immunity must persist even if move-type conversion is possible.
# Existing stable type checks and quiet traits are retained, and opposing
# immunity-bypass traits are not admitted. No change to native damage.
anchor='static u32 SG276Reserve(enum BattlerId b)\n{';assert s.count(anchor)==1;s=s.replace(anchor,'/* Independent Psychic immunity fallback. No future flinch credit. */\n'+b+'\n'+anchor)
a='slot=SG323OpeningReserve(b);return slot<PARTY_SIZE?slot:SG324GhostReserve(b);';assert s.count(a)==1;s=s.replace(a,'slot=SG323OpeningReserve(b);if (slot<PARTY_SIZE) return slot;\n    slot=SG324GhostReserve(b);return slot<PARTY_SIZE?slot:SG325DarkReserve(b);');o.write_text(s)
