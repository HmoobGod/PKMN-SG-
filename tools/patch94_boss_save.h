#ifndef SG_BOSS_SAVE_H
#define SG_BOSS_SAVE_H
/* Host-only native menu admission after witnessed Cybil victory. */
static unsigned bs_stage,bs_steps,bs_down;
static bool bs_finished,bs_fail;
static bool bs_identity(const Sample*s){
 if(!s->valid||s->cb!=FIELD||s->cb1!=FIELD1||s->in||s->transition||s->fading||s->mapg||s->mapn!=26||s->x!=46||s->y!=24||!settled(s)||s->party!=6||s->trainer!=343||!s->trainerflag||s->flags!=TRAINER||s->outcome!=1||s->saved!=TRAINER_END||(s->counter!=111&&s->counter!=112))return false;
 const unsigned char*p=guest(0x020390f8,576);if(!p)return false;
 for(unsigned i=0;i<6;i++)if(memcmp(p+96*i,fc_ids[i],8))return false;
 return true;
}
static bool bs_field(const Sample*s){return bs_identity(s)&&!s->locked&&s->scriptstatus==2&&!s->starttask&&!s->choice&&!s->activeprinters;}
static void bs_log(const char*name){const unsigned char*p=guest(0x020390f8,576);printf("%s %lu ",name,frame);if(p)print_hex_bytes(p,576);puts("");}
static void bs_stop(void){bs_fail=true;setkeys(core,0);puts("BOSS_SAVE_HOLD");}
static void bs_command(const char*line){
 Sample s=sample();unsigned n=0,k=0;char extra;
 if(bs_fail||!fc_won||!fc_terminal||!bs_identity(&s)||!fc_keys_clear()){bs_stop();goto end;}
 if(!strcmp(line,"boss-save-export\n")){
  if(!bs_finished||bs_stage!=4||s.counter!=112||!bs_field(&s)){bs_stop();goto end;}
  void*a=NULL,*b=NULL;size_t an=clone(core,&a),bn=clone(core,&b);if(an!=131072||bn!=an||!a||!b||memcmp(a,b,an))die("clone");writefile("export.sav",a,an);free(a);free(b);puts("BOSS_NATIVE_EXPORT");goto end;
 }
 if(bs_finished){bs_stop();goto end;}
 if(sscanf(line,"boss-save-key %u %c",&k,&extra)==1){
  n=1;
  if(bs_stage==0&&k==8&&s.counter==111&&bs_field(&s)&&!s.menu&&!s.savecb){bs_stage=1;}
  else if(bs_stage==1&&s.counter==111&&s.menu==MENU_INPUT&&!s.savecb&&s.starttask&&!s.choice&&s.cursor<s.numactions&&s.numactions<=10){
   if(k==1&&s.action==SAVE_ACTION)bs_stage=2;
   else if(k==128&&s.action!=SAVE_ACTION&&bs_down++<9){}
   else{bs_stop();goto end;}
  }else if(bs_stage==2&&k==1&&s.counter==111&&s.menu==SAVE_CALLBACK&&s.savecb==SAVE_CONFIRM&&s.yescursor==0){bs_stage=3;}
  else{bs_stop();goto end;}
 }else if(sscanf(line,"boss-save-wait %u %c",&n,&extra)==1&&n&&n<=600&&bs_stage>0){k=0;}
 else {bs_stop();goto end;}
 for(unsigned i=0;i<n;i++){
  if(++bs_steps>3600||!bs_identity(&s)){bs_stop();break;}
  setkeys(core,k);uint32_t old=u32(board()+0x14d8);runframe(core);setkeys(core,0);if(u32(board()+0x14d8)!=old+1)die("save frame delta");frame++;s=sample();
  printf("BS %lu %u %u %u %08x %08x %u %u\n",frame,bs_stage,k,s.counter,s.menu,s.savecb,s.cursor,s.yescursor);guardlog(&s);
  if(!bs_identity(&s)){bs_stop();break;}
  if(bs_stage==3&&s.counter==112&&bs_field(&s)&&!s.starttask){bs_finished=true;bs_stage=4;bs_log("BOSS_SAVED_PARTY");puts("BOSS_SAVE_READY_EXPORT");break;}
 }
 end:setkeys(core,0);s=sample();guardlog(&s);snap();
}
#endif
