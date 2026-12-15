from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='228edef54f6a64c11a3e1d3464b93ac66518fc4f24cbb1c14330e3c6342d9242';assert not o.exists()
a=s.index('static u32 SG282Pair(');b=s.index('/* Patch283:',a);f=s[a:b]
def rep(x,y):
 global f
 assert f.count(x)==1,x;f=f.replace(x,y)
rep('SG282Pair(const struct SG273Action acts[2])','SG316SleepPair(const struct SG273Action acts[2],u32 reserves)')
rep('    enum BattlerId h=','    if (!reserves || reserves>2) return 0;\n    enum BattlerId h=')
rep('u32 raw=0,hp=', 'u32 raw=0,remaining=0,hp=')
rep('u32 ordinary=0;','u32 ordinary=0,peak=0;')
rep('''                if (f==s->target && !SG132AdditionalBlock(v,m) && !SGTacticalRedirectRisk(f,v,m)
                    && SG143Accuracy(f,v,m)>=75 && min(SGTacticalDamageRange(f,v,m,ft,vt).low,SG143DamageRollsMode(f,v,m,ft,vt,pw,0,NULL,FALSE,FALSE).low)>=hp) rescue=TRUE;''','''                u32 crit=max(SG143DamageRollsMode(f,v,m,ft,vt,pw,0,NULL,TRUE,FALSE).high,
                    uq4_12_multiply_by_int_half_down(GetConfig(B_CRIT_MULTIPLIER)>=GEN_6?UQ_4_12(1.5):UQ_4_12(2.0),hi)+1);
                peak=max(peak,crit);''')
rep('raw+=ordinary;','raw+=ordinary;if (f==s->target) remaining+=peak;')
rep('u32 margin=hp*1000/mhp;', '''/* Sleep is credited for this turn only, not the following turn.
         * A quarter-HP precaution per unseen reserve is not a true bound. */
        u32 cushion=reserves*((mhp+3)/4),cost=remaining+cushion;
        if (cost>=hp) return 0;
        if (remaining && 2*remaining+cushion>=hp) rescue=TRUE;
        u32 margin=(hp-cost)*1000/mhp;''')
s=s[:b]+f+s[b:]
anchor='''            if (originalViable) {bestSlot=os;bestTarget=ot;}
            if (best) goto sg137_selected;
        }
        if (!reserves && SG273Scope()'''
assert s.count(anchor)==1
s=s.replace(anchor,'''            if (originalViable) {bestSlot=os;bestTarget=ot;}
            if (best) goto sg137_selected;
            /* Separate sleep admission, no change to existing support paths. */
            count[0]=count[1]=0;modeled=TRUE;originalViable=FALSE;
            for (u32 b=0;b<4;b+=2) for (u32 i=0;i<MAX_MON_MOVES;i++)
            {
                if (!SGTacticalMovePPAvailable(b,i)) continue;
                enum Move m=gBattleMons[b].moves[i];bool32 known=FALSE;
                for (u32 t=0;t<4;t++)
                {
                    struct SG273Action a;
                    if (!SG282Read(b,m,t,&a)) continue;
                    known=TRUE;
                    if (a.role!=SG273_ATTACK && a.role!=SG282_SLEEP) continue;
                    if (a.role==SG273_ATTACK && gBattleMons[b].pp[i]<2+reserves) continue;
                    if (b==battler && ((r->unusableMask&(1u<<i)) || !info->currentPp[i])) continue;
                    if (b!=battler && prior && (prior->move!=m || prior->target!=t)) continue;
                    if (count[b/2]>=16) {modeled=FALSE;continue;}
                    slots[b/2][count[b/2]]=i;opts[b/2][count[b/2]++]=a;
                }
                if (!known) modeled=FALSE;
            }
            if (modeled) for (u32 i=0;i<count[0];i++) for (u32 j=0;j<count[1];j++)
            {
                struct SG273Action pair[2]={opts[0][i],opts[1][j]};u32 score=SG316SleepPair(pair,reserves);
                u8 ms=slots[battler/2][battler==0?i:j],mt=pair[battler/2].target;
                if (score && ms==os && mt==ot) originalViable=TRUE;
                if (score>best) {best=score;bestSlot=ms;bestTarget=mt;}
            }
            if (originalViable) {bestSlot=os;bestTarget=ot;}
            if (best) goto sg137_selected;
        }
        if (!reserves && SG273Scope()''')
o.write_text(s)
