/* Host-only explicit disposable controller bench; no automatic input choices,
 * guest writes, save patches or native behavior modification. Every requested
 * key is logged. Normal native callbacks own menu/transition timing. */
static void native_controls(const char *line){
 const char *a=getenv("SG_PATCH105_NATIVE_TEST");unsigned n,k;char extra;Sample s=sample();
 if(!a||strcmp(a,"yes"))goto reject;
 if(!strcmp(line,"native-export\n")){
  if(!s.valid||s.cb!=FIELD||s.cb1!=FIELD1||s.in||s.transition||s.fading||s.locked||s.starttask||s.choice||s.activeprinters||!settled(&s)||!fc_keys_clear()||s.counter<116||s.counter>120||s.party!=6)goto reject;
  void *p=NULL,*q=NULL;size_t pn=clone(core,&p),qn=clone(core,&q);
  if(pn!=131072||qn!=pn||!p||!q||memcmp(p,q,pn))die("native clone mismatch");
  writefile("export.sav",p,pn);free(p);free(q);puts("NATIVE_EXPORT");goto end;
 }
 if(sscanf(line,"native-step %u %u %c",&n,&k,&extra)!=2||!n||n>600|| (k&& (n>8||!(k==1||k==2||k==8||k==16||k==32||k==64||k==128))))goto reject;
 printf("NATIVE_INPUT %lu %u %u\n",frame,n,k);
 for(unsigned i=0;i<n;i++){
  setkeys(core,k);uint32_t old=u32(board()+0x14d8);runframe(core);setkeys(core,0);if(u32(board()+0x14d8)!=old+1)die("native frame delta");frame++;
  trace();trace_single();trace_enemy();tactical32_capture();s=sample();guardlog(&s);
  if(k&&(s.in||s.transition||s.fading)&&n>1)break;
 }
 goto end;
 reject:puts("NATIVE_CONTROL_HOLD");
 end:setkeys(core,0);s=sample();guardlog(&s);snap();
}
