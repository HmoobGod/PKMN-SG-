from pathlib import Path
import sys
p=Path(sys.argv[1])
def edit(name,pairs):
 f=p/name;s=f.read_text()
 for a,b in pairs:
  assert s.count(a)==1,(name,a,s.count(a));s=s.replace(a,b)
 f.write_text(s)
edit('replacement_probe.h',[('v->trainer==343','v->trainer==79'),('v->counter==104','v->counter==111')])
edit('owner_select.h',[('s.trainer==CYBIL','s.trainer==79'),('s.counter==104','s.counter==111'),('s.x==46','s.x==27'),('SG_PATCH90_OWNER_CHOICE_AUTHORIZED','SG_PATCH91_OWNER_CHOICE_AUTHORIZED'),('SG_PATCH90_OWNER_CHOICE"','SG_PATCH91_OWNER_CHOICE"'),('!auth||strcmp(auth,"yes")||!choice||strncmp','!auth||strcmp(auth,"yes")||strncmp'),('*choice=getenv("SG_PATCH91_OWNER_CHOICE");','*choice=getenv("SG_PATCH91_OWNER_CHOICE");'),('if(strcmp(choice,expected)||strcmp(line,command))goto reject;','if((choice&&strcmp(choice,expected))||strcmp(line,command))goto reject;'),('trace();trace_single();trace_enemy();Sample s=sample();','trace();trace_single();trace_enemy();tactical32_capture();Sample s=sample();')])
edit('bridge.c',[('0x7e6/8','0x54f/8'),('0x7e6%8','0x54f%8'),('s.x!=46||s.y!=23','s.x!=27||s.y!=23'),('SG_PATCH90_DISPOSABLE_NATIVE_AUTHORIZED','SG_PATCH91_DISPOSABLE_NATIVE_AUTHORIZED'),('SG_PATCH26_MENU_PROBE_AUTHORIZED','SG_PATCH91_MENU_PROBE_AUTHORIZED'),('strcmp(line,"resume\\n")&&strncmp','strcmp(line,"resume\\n")&&strcmp(line,"observe-replacement\\n")&&strncmp(line,"owner-select ",13)&&strcmp(line,"continue-trainer\\n")&&strncmp')])
edit('test_replacement_probe.c',[('v.counter=104','v.counter=111'),('v.trainer=343','v.trainer=79')])
