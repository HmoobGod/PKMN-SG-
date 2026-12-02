from pathlib import Path
import sys
p=Path(sys.argv[1]);
def edit(n,pairs):
 f=p/n;s=f.read_text()
 for a,b in pairs:
  assert s.count(a)==1,(n,a,s.count(a));s=s.replace(a,b)
 f.write_text(s)
edit('replacement_probe.h',[('v->counter==104','v->counter==111')])
edit('test_replacement_probe.c',[('v.counter=104','v.counter=111')])
edit('owner_select.h',[('s.trainer==CYBIL','s.trainer==343'),('s.counter==104','s.counter==111'),('s.y==23','s.y==24'),('SG_PATCH92_OWNER_CHOICE_AUTHORIZED','SG_PATCH93_OWNER_CHOICE_AUTHORIZED'),('SG_PATCH92_OWNER_CHOICE"','SG_PATCH93_OWNER_CHOICE"'),('if(strcmp(choice,expected)||strcmp(line,command))goto reject;','char identity[80];snprintf(identity,sizeof identity,"%08x %08x %u",pid,ot,species);if(strcmp(choice,identity)||strcmp(line,command))goto reject;'),('trace();trace_single();trace_enemy();Sample s=sample();','trace();trace_single();trace_enemy();tactical32_capture();Sample s=sample();')])
edit('bridge.c',[('0x7e6/8','0x657/8'),('0x7e6%8','0x657%8'),('s.y!=23','s.y!=24'),('SG_PATCH92_DISPOSABLE_NATIVE_AUTHORIZED','SG_PATCH93_DISPOSABLE_NATIVE_AUTHORIZED'),('SG_PATCH26_MENU_PROBE_AUTHORIZED','SG_PATCH93_MENU_PROBE_AUTHORIZED'),('strcmp(line,"resume\\n")&&strncmp','strcmp(line,"resume\\n")&&strcmp(line,"observe-replacement\\n")&&strncmp(line,"owner-select ",13)&&strcmp(line,"continue-trainer\\n")&&strncmp')])
f=p/'trainer_continue.h';s=f.read_text().replace('SG_PATCH92_FULL_TRAINER_AUTHORIZED','SG_PATCH93_FULL_TRAINER_AUTHORIZED').replace('s->counter!=104','s->counter!=111').replace('!at_trainer(s)||s->trainer!=CYBIL','(s->x!=46||s->y!=24)||s->trainer!=343').replace('fc_gate.ey=23','fc_gate.ey=24').replace('trace();trace_single();trace_enemy();s=sample();','trace();trace_single();trace_enemy();tactical32_capture();s=sample();')
s=s.replace('if(valid){observe(&gate,&s);manual_input_hold(&s);}else gate.phase=HOLD;','if(valid){if(!s.in&&s.outcome==1){gate.phase=TRAINER_RETURN;if(s.cb==FIELD&&s.cb1==FIELD1&&!s.locked&&!s.fading&&!s.transition&&settled(&s)&&s.trainerflag){if(++gate.stable>=STABLE)gate.phase=SAVE_READY;}else gate.stable=0;}manual_input_hold(&s);}else gate.phase=HOLD;').replace('!freefield(&s)||!settled(&s)','s.cb!=FIELD||s.cb1!=FIELD1||s.locked||s.fading||s.transition||!settled(&s)')
f.write_text(s)
