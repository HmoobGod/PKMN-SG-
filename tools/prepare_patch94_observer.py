"""Reproduce Patch94 host-only changes from exact Patch93 observer.
Launch environment must supply SG_PATCH94_OWNER_CHOICE_1 through _4
as separately preselected native PID/OT/species triples. Never place private
fixture identities in a public repository. Optional --save-candidate applies
the second, unaccepted Save test; retain the successful first host separately.
"""
from pathlib import Path
import sys
p=Path(sys.argv[1])
def edit(n,a,b):
 f=p/n;s=f.read_text();assert s.count(a)==1,(n,a,s.count(a));f.write_text(s.replace(a,b))
for n in ('bridge.c','owner_select.h','trainer_continue.h'):
 f=p/n;f.write_text(f.read_text().replace('SG_PATCH93','SG_PATCH94'))
edit('owner_select.h','static bool oc_used;','static bool oc_used;\nstatic unsigned oc_completed;\n#define OC_MAX_REPLACEMENTS 4u')
edit('owner_select.h','*choice=getenv("SG_PATCH94_OWNER_CHOICE");','*choice=NULL;\n char name[64];snprintf(name,sizeof name,"SG_PATCH94_OWNER_CHOICE_%u",oc_completed+1);choice=getenv(name);')
edit('owner_select.h','if(oc_used)goto reject;','if(oc_used||oc_completed>=OC_MAX_REPLACEMENTS)goto reject;')
edit('owner_select.h','oc_resume_frame=frame;printf("OWNER_RESUME_READY','oc_completed++;oc_resume_frame=frame;printf("OWNER_RESUME_READY')
edit('trainer_continue.h','static void trainer_continue(void){','''/* A fresh exact native request alone may re-arm test-only menu admission. */
static bool fc_pause_replacement(const Sample*s){
 if(oc_completed>=OC_MAX_REPLACEMENTS||!fc_started||fc_terminal||!oc_resume_frame||frame<=oc_resume_frame||!fc_keys_clear()||s->keys||s->choice||s->starttask||s->counter!=111||s->party!=6||s->mapg!=0||s->mapn!=26||s->x!=46||s->y!=24||!s->in||s->cb!=BATTLE_MAIN||s->saved!=TRAINER_END||s->flags!=TRAINER||s->trainer!=343||s->trainerflag||s->outcome||r32(0x02001c6c)!=fc_res||r32(0x02001abc)!=fc_bs)return false;
 RPView v;if(!replacement_sample(&v)||!rp_scope(&v)||v.cb!=RP_BATTLE||v.controller!=RP_OPEN)return false;
 const unsigned char*p=guest(0x020390f8,576);if(!p)return false;
 for(unsigned i=0;i<6;i++)if(memcmp(p+96*i,fc_ids[i],8))return false;
 if(!manual_input_hold(s)||replacement_request_frame!=frame||replacement_request_battler!=v.battler)return false;
 fc_started=false;fc_watch_enabled=false;oc_used=false;replacement_probe_used=false;oc_ready_frame=0;oc_ready_bs=0;memset(&oc_ready,0,sizeof oc_ready);oc_resume_frame=0;
 printf("FULL_REPLACEMENT_PAUSE %lu completed %u battler %u\\n",frame,oc_completed,v.battler);return true;
}
static void trainer_continue(void){''')
edit('trainer_continue.h','bool valid=fc_scope(&s,&gate);','if(fc_pause_replacement(&s)){guardlog(&s);return;}\n  bool valid=fc_scope(&s,&gate);')
if '--save-candidate' in sys.argv[2:]:
 edit('trainer_continue.h','static bool fc_started,fc_terminal;','static bool fc_started,fc_terminal,fc_won;')
 edit('trainer_continue.h','printf("FULL_READY %lu %u\\n",frame,fc_steps);fc_terminal=true;','printf("FULL_READY %lu %u\\n",frame,fc_steps);fc_won=true;fc_terminal=true;')
 edit('bridge.c','#include "trainer_continue.h"','#include "trainer_continue.h"\n#include "boss_save.h"')
 edit('bridge.c','if(strcmp(line,"inspect\\n")','if(!strncmp(line,"boss-save-",10)){bs_command(line);continue;}if(strcmp(line,"inspect\\n")')
 (p/'boss_save.h').write_bytes(Path(__file__).with_name('patch94_boss_save.h').read_bytes())
