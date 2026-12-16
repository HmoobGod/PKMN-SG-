"""Native midbattle Ice Scales drain admission: direct accepted340."""
from pathlib import Path
import hashlib,sys
src,out=map(Path,sys.argv[1:]);raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()=='345a1e959b8569ac0bb75db856d5702caf126b47a0c79232707015fa5017ce79';s=raw.decode()
# Keep every old scope mode unchanged; add isolated enemy Ice Scales + actor clean traits.
for t in ('gBattleMons[b].ability','gBattleMons[b].innates[j]'):
 k=f'!(scopeMode==7 && SG340DrainQuiet(b,h,{t}))';assert s.count(k)==1
 s=s.replace(k,k+f' && !(scopeMode==8 && (SG340DrainQuiet(b,h,{t}) || ((b&1) && {t}==ABILITY_ICE_SCALES)))')
k='static bool32 SG340DrainAdmission(enum BattlerId h,enum BattlerId target,enum Move m);';assert s.count(k)==1
s=s.replace(k,k+'\nstatic bool32 SG341DrainMode(enum BattlerId h,enum BattlerId target,enum Move m,bool32 midIce);')
k='    for (u32 i = 0; i < MAX_MON_MOVES; i++)\n    {\n        enum Move move = info->moves[i];';a=s.index('static u32 SGTacticalRankWithPlanScores(');b=s.index(k,a)
s=s[:b]+'''    /* Correct Ice Scales ranges ONLY in a certified new drain comparison.
     * Ordinary behavior elsewhere (including all accepted340 cases) is unchanged. */
    enum Move iceDrain=MOVE_NONE;
    if (!single && gBattleTurnCounter && SGTacticalTrait(foe,ABILITY_ICE_SCALES))
        for (u32 j=0;j<MAX_MON_MOVES;j++) if (!(mask&(1u<<j)) && info->currentPp[j]
            && GetMoveEffect(info->moves[j])==EFFECT_ABSORB && SG341DrainMode(battler,foe,info->moves[j],TRUE))
            {iceDrain=info->moves[j];break;}
'''+s[b:]
k='&& (single || GetMoveEffect(move)!=EFFECT_ABSORB || !SG340DrainAdmission(battler,foe,move))) continue;';assert s.count(k)==1
s=s.replace(k,'&& (single || GetMoveEffect(move)!=EFFECT_ABSORB || (move!=iceDrain && !SG340DrainAdmission(battler,foe,move)))) continue;')
k='        u32 damage = range.high;';b=s.index(k,s.index('static u32 SGTacticalRankWithPlanScores('))
s=s[:b]+'''        if (iceDrain!=MOVE_NONE && (move==iceDrain || (GetMoveEffect(move)==EFFECT_HIT && GetMoveType(move)==GetMoveType(iceDrain)))) {
            range.low=range.low/2>2?range.low/2-2:0;
            range.high=(range.high+1)/2+2;
        }
'''+s[b:]
k='static bool32 SG340DrainAdmission(enum BattlerId h,enum BattlerId target,enum Move m)\n{';assert s.count(k)==1
s=s.replace(k,'''static bool32 SG340DrainAdmission(enum BattlerId h,enum BattlerId target,enum Move m)
{
    return SG341DrainMode(h,target,m,FALSE);
}
static bool32 SG341DrainMode(enum BattlerId h,enum BattlerId target,enum Move m,bool32 midIce)
{''')
a=s.index('static bool32 SG341DrainMode(enum BattlerId h,enum BattlerId target,enum Move m,bool32 midIce)\n{');b=s.index('\n#endif\nbool32 SGReconstructionConsumeDoubleMoveRequest',a);f=s[a:b]
f=f.replace('!SG331ScopeMode(h,7)','!SG331ScopeMode(h,midIce?8:7)')
f=f.replace('    enum BattlerId a=h^2;','''    enum BattlerId a=h^2;
    /* Previously executed ordinary pair, naturally damaged actor and both
     * live Ice Scales foes. Earlier actions are NOT ignored: all potential
     * full critical hits must be survived before any recovery is credited. */
    if (midIce && (!gBattleTurnCounter || !SG326Plain(h,gLastResultingMoves[h],FALSE)
        || gLastMoves[h]!=gLastResultingMoves[h] || !SG326Plain(a,gLastResultingMoves[a],TRUE)
        || gLastMoves[a]!=gLastResultingMoves[a]
        || !SGTacticalTrait(1,ABILITY_ICE_SCALES) || !SGTacticalTrait(3,ABILITY_ICE_SCALES))) return FALSE;''')
f=f.replace('|| !SG274BeforeFoe(h,e,m)','|| (!midIce && !SG274BeforeFoe(h,e,m))')
f=f.replace('        low=min(low,drain.low);','''        low=min(low,drain.low);
        /* Same native special type/category and neutral state: Ice Scales
         * halves both candidates. Round down for drain and up for ordinary;
         * no positive damage credit for the trait. */
        if (midIce) low=low/2>1?low/2-1:0;''')
f=f.replace('|| !SG273AttackRange(h,e,o,&l,&u) || !SG274BeforeFoe(h,e,o)\n                || low<u || gBattleMons[h].pp[j]<2) return FALSE;','''|| !SG273AttackRange(h,e,o,&l,&u) || (!midIce && !SG274BeforeFoe(h,e,o))
                || (midIce && (IsWindMove(o) || IsSlicingMove(o) || GetMovePower(o)>=GetMovePower(m)))
                || low<(midIce?(u+1)/2+1:u) || gBattleMons[h].pp[j]<2) return FALSE;''')
assert 'low<(midIce?' in f
s=s[:a]+f+s[b:];out.write_text(s)
