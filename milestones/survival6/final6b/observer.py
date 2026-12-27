from pathlib import Path
p=Path('candidate/lab/host/tactical_audit32.py')
s=p.read_text()
a='  if offensive:\n'
assert s.count(a)==1
s=s.replace(a,'''  sustain=(move==577 and after['turn']==0) or (move in (202,577) and u16(m,42)==u16(m,46))
  if sustain:
   need(before["mons"][b][12:20]==m[12:20] and before["mons"][b][37:41]==m[37:41],"special move and PP continuity")
   need(mask_known and r[phase]==3 and m[37+slot]>=3 and notice_match(after,b,move,target),'special opening receipt')
   def row4(mid):return rom[MOVE_BASE+MOVE_SIZE*mid:MOVE_BASE+MOVE_SIZE*(mid+1)]
   d=row4(move)
   need((d[10]&31,u16(d,10)>>7,d[12]&127,d[16],d[22]&1,d[36])==({202:(13,75,100,0,0,50),577:(19,50,100,0,1,75)}[move]),'special opening metadata')
   alt=[u16(m,12+2*j) for j in range(4) if m[37+j] and not r[mask]&(1<<j) and j!=slot]
   need(any(metadata(rom,o)==(1,1,1) and row4(o)[10]&31==d[10]&31 and row4(o)[16]==0 and 0<u16(row4(o),10)>>7<u16(d,10)>>7 for o in alt),'special ordinary alternative')
   for z0 in (before,after):
    need(not z0['absent'] and not z0['field'] and not any(z0['side']) and all(alive(z0,i) and not u32(z0['mons'][i],84) and z0['mons'][i][24:31]==bytes([6]*7) for i in range(4)),'special live field')
  elif offensive:
''').replace("   if offensive:need(not absent", "   if offensive or sustain:need(not absent")
p.write_text(s)
