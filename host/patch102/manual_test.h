/* Explicit, disposable native controller test; no guest writes or policy-generated keys. */
static bool mt_active,mt_won;static unsigned mt_frames;static uint32_t mt_ids[6][2];
static unsigned mt_rival(void){uint32_t sb=r32(0x030040c4);return r16(sb+2*(0x40de - 0x325f));}
static bool mt_scope(Sample*s){
 if(!s->valid||s->mapg!=24||s->mapn!=25||s->party!=6||s->counter!=114||s->trainer!=879||mt_rival()<9||mt_rival()>10||s->outcome>1)return false;
 const unsigned char*p=guest(0x020390f8,576);if(!p)return false;unsigned mask=0;
 for(unsigned i=0;i<6;i++){unsigned j;for(j=0;j<6;j++)if(!(mask&(1u<<j))&&u32(p+96*i)==mt_ids[j][0]&&u32(p+96*i+4)==mt_ids[j][1])break;if(j==6)return false;mask|=1u<<j;}return true;
}
static bool mt_choice(void){unsigned exec=r32(0x02001d2c);uint32_t res=r32(0x02001c6c);if(!guest(res,0x1110))return false;
 for(unsigned b=0;b<4;b+=2)if(exec&(1u<<b)&&r8(0x030001a4+b)==1){unsigned cmd=r8(res+16+512*b);uint32_t cb=r32(0x03002e44+4*b);if((cmd==17&&cb==0x08065781u)||(cmd==19&&(cb==0x080647ddu||cb==0x080642c9u)))return true;}return false;}
static void mt_command(const char*line){Sample s=sample();unsigned n=0,k=0;char extra;const char*auth=getenv("SG_PATCH102_MANUAL_TEST_AUTHORIZED");
 if(!auth||strcmp(auth,"yes"))goto reject;
 if(!strcmp(line,"manual-test-begin\n")){
  if(mt_active||!s.in||s.cb!=BATTLE_MAIN||s.flags!=TRAINER||s.trainer!=879||s.counter!=114||s.outcome||s.x!=33||s.y!=8||mt_rival()!=9||!fc_keys_clear())goto reject;
  const unsigned char*p=guest(0x020390f8,576);if(!p)goto reject;for(unsigned i=0;i<6;i++){mt_ids[i][0]=u32(p+96*i);mt_ids[i][1]=u32(p+96*i+4);}mt_active=true;fc_watch_enabled=false;printf("MT_BEGIN %lu\n",frame);goto end;
 }
 if(!mt_active||!mt_scope(&s))goto reject;
 if(sscanf(line,"manual-test-key %u %c",&k,&extra)==1){n=1;if(!fc_keys_clear()||!(k==1||k==2||k==16||k==32||k==64||k==128))goto reject;
  if(s.in&&s.cb==BATTLE_MAIN){if(!mt_choice()&&!(k==1&&r32(0x02001d2c)))goto reject;}
  else if(s.cb!=RP_MENU&&!(mt_won&&!s.in&&s.cb==FIELD&&s.locked&&k==1))goto reject;
 }else if(sscanf(line,"manual-test-wait %u %c",&n,&extra)==1&&n&&n<=600){k=0;}else goto reject;
 for(unsigned i=0;i<n&&mt_frames<24000;i++){
  if(!mt_scope(&s))goto reject;
  if(!k&&i>0&&s.cb==BATTLE_MAIN&&mt_choice()&&fc_keys_clear())break;
  setkeys(core,k);uint32_t old=u32(board()+0x14d8);runframe(core);setkeys(core,0);if(u32(board()+0x14d8)!=old+1)die("manual test frame delta");frame++;mt_frames++;
  trace();trace_single();trace_enemy();tactical32_capture();s=sample();guardlog(&s);printf("MT %lu %u %08x %u %u %u %u\n",frame,k,s.cb,s.in,s.outcome,mt_rival(),s.trainerflag);
  if(s.outcome==1)mt_won=true;
  if(mt_won&&!s.in&&s.cb==FIELD&&!s.locked&&mt_rival()==10){puts("MT_VICTORY_FIELD");break;}
  if(k)break;
 }
 goto end;
 reject:puts("MT_HOLD");
 end:setkeys(core,0);s=sample();guardlog(&s);snap();
}
