from pathlib import Path
import hashlib,sys
p,o=map(Path,sys.argv[1:]);s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='2d1f2ddf13a4bdf547b715cb01dda185180c4e39b23cfe57bb93232d2caa8200';assert not o.exists()
a=s.index('static u32 SG280Pair(');b=s.index('/* Patch313:',a);f=s[a:b]
def rep(x,y):
 global f
 assert f.count(x)==1,x;f=f.replace(x,y)
rep('SG280Pair(', 'SG315HealPair(')
rep('if (!kills || (healer==4 && acts[0].target==acts[1].target)) return 0;', 'if (kills!=1 || healer==4) return 0;')
rep('const struct SG273Action *s=healer==4?NULL:&acts[healer/2];','''const struct SG273Action *s=&acts[healer/2];
    if ((s->move!=MOVE_HEAL_PULSE && s->move!=MOVE_LIFE_DEW)
        || !SG252ProtectionAlternative(healer,s->move)) return 0;''')
rep('if (kill[f]!=4 && !SG132AdditionalBlock(v,m) && !SGTacticalRedirectRisk(f,v,m)\n                    && SG143Accuracy(f,v,m)>=75 && min(SGTacticalDamageRange(f,v,m,ft,vt).low,SG143DamageRollsMode(f,v,m,ft,vt,pw,0,NULL,FALSE,FALSE).low)>=own) rescue=TRUE;', '/* No credit for a removed foe, or for repeated future healing. */')
rep('SGTacticalPressure(v,vt)>raw || early>=own','SGTacticalPressure(v,vt)>raw || early')
rep('if (healVictim && raw>=own && after>own) rescue=TRUE;', '''/* A nonlethal current turn can still threaten next-turn survival.
         * Count only immediate, capped native healing; require it to
         * cross the existing two-round critical-plus-reserve budget. */
        if (healVictim && cost>=own && after>own) rescue=TRUE;''')
s=s[:b]+f+s[b:]
anchor='''                    u32 score=SG314RedirectPair(pair,reserves);
                    if (score>best) {best=score;bestSlot=i;bestTarget=t;}
                }
            }
            }
            if (best) goto sg137_selected;'''
assert s.count(anchor)==1
s=s.replace(anchor,anchor.replace('            if (best) goto sg137_selected;', '''            if (modeled && !best) for (u32 i=0;i<count[0];i++) for (u32 j=0;j<count[1];j++)
            {
                struct SG273Action pair[2]={opts[0][i],opts[1][j]};
                u32 score=SG315HealPair(pair,reserves);
                u8 ms=slots[battler/2][battler==0?i:j],mt=pair[battler/2].target;
                if (score && ms==os && mt==ot) originalViable=TRUE;
                if (score>best) {best=score;bestSlot=ms;bestTarget=mt;}
            }
            if (originalViable) {bestSlot=os;bestTarget=ot;}
            if (best) goto sg137_selected;'''))
o.write_text(s)
