"""Whole-ROM frame timing check with py65: F6 bank switching, WSYNC, VSYNC and TIM64T modelled.
Counts scanlines per frame in several game states. Not a TIA renderer; no pixel output."""
from pathlib import Path
import re,json,sys
from py65.devices.mpu6502 import MPU
root=Path(__file__).resolve().parents[1]
rom=(root/'build'/'TheCabin_NTSC_F6.bin').read_bytes()
syms={m[1]:int(m[2],16) for l in (root/'build/bank0.sym').read_text().splitlines() if (m:=re.match(r'^(\w+)\s+([0-9a-f]{4})\s',l))}

class Machine:
 def __init__(s):
  s.bank=0;s.ram=bytearray(128);s.clock=0;s.expiry=0;s.swcha=0xFF;s.fire=0x80;s.reset=1
  s.vsync_lines=[];s.wsync=False;s.pending=[];s.vblank=2;s.late_wsync=[]
 def __len__(s):return 0x10000
 def __getitem__(s,a):
  if isinstance(a,slice):return [s[i] for i in range(*a.indices(0x10000))]
  a&=0x1FFF
  if a&0x1000:
   if 0x1FF6<=a<=0x1FF9:s.bank=a-0x1FF6
   return rom[s.bank*4096+(a&0xFFF)]
  if a&0x80 and not a&0x200:return s.ram[a&0x7F]
  if a&0x280==0x280:
   r=a&0x2FF
   if r==0x280:return s.swcha
   if r==0x282:return 0x0A|s.reset
   if r==0x284:return max(0,(s.expiry-s.clock)//64)&0xFF
   if r==0x285:return 0x80 if s.clock>=s.expiry else 0
   return 0
  if a&0x0F==0x0C:return s.fire
  return 0
 def __setitem__(s,a,v):
  a&=0x1FFF
  if a&0x1000:
   if 0x1FF6<=a<=0x1FF9:s.bank=a-0x1FF6
   return
  if a&0x80 and not a&0x200:s.ram[a&0x7F]=v;return
  if a&0x280==0x280:
   if a&0x2FF==0x296:s.expiry=s.clock+v*64
   return
  reg=a&0x3F
  s.pending.append((reg,v))
  if reg==0x02:s.wsync=True
  elif reg==0x01:s.vblank=v
  elif reg==0x00 and v&2:s.vsync_lines.append(s.clock//76)

def run(setup,frames=6,input_fn=None,on_write=None):
 m=Machine();c=MPU(memory=m);c.pc=rom[0xFFC]|rom[0xFFD]<<8
 last=0;applied=False
 while len(m.vsync_lines)<frames+1:
  before=c.processorCycles;c.step();m.clock+=c.processorCycles-before
  if m.pending:
   if on_write:
    for reg,v in m.pending:on_write(m.clock-1,reg,v)
   # A WSYNC landing in the first cycles of a visible line means the previous line overran.
   if any(reg==2 for reg,_ in m.pending) and not m.vblank&2 and (m.clock-1)%76<3:
    m.late_wsync.append(((m.clock-1)//76,(m.clock-1)%76,hex(c.pc)))
   m.pending.clear()
  if m.wsync:m.wsync=False;m.clock=-(-m.clock//76)*76
  if len(m.vsync_lines)!=last:
   last=len(m.vsync_lines)
   if not applied and last>=3:setup(m);applied=True
   if input_fn:input_fn(m,last)
 assert not m.late_wsync,m.late_wsync[:5]
 starts=m.vsync_lines
 return [b-a for a,b in zip(starts,starts[1:])]

def ram(addr,value):
 def f(m):m.ram[addr&0x7F]=value
 return f
def many(*fs):
 def f(m):
  for g in fs:g(m)
 return f
if __name__=='__main__':
 A=syms
 cases={
  'start_doors_closed':many(),
  'both_doors_open_two_monsters':many(ram(A['DoorOpen'],1),ram(A['DoorOpen']+1,1),ram(A['HP'],1),ram(A['HP']+1,1),ram(A['MonsterX'],40),ram(A['MonsterX']+1,110),ram(A['MonsterY'],60),ram(A['MonsterY']+1,120)),
  'left_open_monster_in_door_rows':many(ram(A['DoorOpen'],1),ram(A['HP'],1),ram(A['MonsterX'],28),ram(A['MonsterY'],90)),
  'right_open_girl_at_door':many(ram(A['DoorOpen']+1,1),ram(A['PlayerX'],124),ram(A['PlayerY'],90)),
  'both_doors_enter_same_frame':many(ram(A['DoorTimer'],1),ram(A['DoorTimer']+1,1),ram(A['Tick'],15)),
  'girl_dead':many(ram(A['Dead'],1),ram(A['HP'],1),ram(A['MonsterX'],76),ram(A['MonsterY'],90)),
 }
 results={}
 for name,setup in cases.items():
  try:lines=run(setup)
  except AssertionError as e:raise AssertionError((name,str(e)))
  results[name]=lines
  assert all(l==262 for l in lines),(name,lines)
 def swing_input(m,n):
  m.fire=0 if n%6<3 else 0x80;m.swcha=0x7F if n%9<5 else 0xBF
 lines=run(many(ram(A['DoorOpen'],1),ram(A['HP'],1),ram(A['MonsterX'],40),ram(A['MonsterY'],60)),frames=30,input_fn=swing_input)
 assert all(l==262 for l in lines),lines;results['moving_and_swinging_30_frames']=lines
 def reset_input(m,n):m.reset=0 if n in (9,10) else 1
 lines=run(many(ram(A['DoorOpen'],1),ram(A['DoorOpen']+1,1)),frames=10,input_fn=reset_input)
 results['game_reset_pressed']=lines
 print(json.dumps({k:{'frames':len(v),'lines':sorted(set(v))} for k,v in results.items()},indent=1))
