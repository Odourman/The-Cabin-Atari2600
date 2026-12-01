"""Focused 6502 logic tests; py65 1.2.0. Not a TIA/hardware emulator."""
from pathlib import Path
import re,json
from py65.devices.mpu6502 import MPU
root=Path(__file__).resolve().parents[1]
syms={m[1]:int(m[2],16) for l in (root/'build/bank0.sym').read_text().splitlines() if (m:=re.match(r'^(\w+)\s+([0-9a-f]{4})\s',l))}
def game():
 c=MPU(); c.memory[0xf000:0x10000]=(root/'build/bank0.bin').read_bytes()
 def call(name):
  c.sp=0xff;c.stPushWord(0x1ff);c.pc=syms[name]
  for _ in range(5000):
   c.step()
   if c.pc==0x200:return
  raise AssertionError('Subroutine did not return')
 call('InitCombat');c.memory[0x82]=76;c.memory[0x84]=90;c.memory[0x86]=15;c.memory[12]=128
 return c,call
checks=[]
# Held level must produce repeated swings, not repeated press edges.
c,call=game();c.memory[0x8e]=28;c.memory[0x8f]=46;c.memory[0x90]=0;c.memory[12]=0
swings=[]
for f in range(50):
 call('Combat')
 if c.memory[0x96]==6:swings.append(f)
assert swings==[0,16,32,48],swings
checks.append({'held_fire_swing_frames':swings})
# Each cardinal direction, logical AABB, one-hit removal. No body overlap.
for direction,(mx,my) in enumerate(((61,90),(84,90),(78,75),(78,104))):
 c,call=game();c.memory[0x94]=direction;c.memory[0x8e]=mx;c.memory[0x8f]=my;c.memory[12]=0
 call('Combat');assert c.memory[0x90]==0,(direction,c.memory[0x9e:0xa0]);assert c.memory[0x91]==0
 checks.append({'hit_direction':direction,'alive':c.memory[0x90],'dead':c.memory[0x91]})
c,call=game();c.memory[12]=0;call('Combat');assert c.memory[0x90]==1
checks.append({'miss_preserves_monster':True})
# Contact has priority over attack, then model freezes until reset.
c,call=game();c.memory[0x8e]=76;c.memory[0x8f]=90;c.memory[12]=0;call('Combat');assert c.memory[0x91]==1 and c.memory[0x90]==1
before=bytes(c.memory[0x8e:0x98]);call('Combat');assert bytes(c.memory[0x8e:0x98])==before
checks.append({'contact_even_with_attack':True,'freeze':True})
call('InitCombat');assert c.memory[0x91]==0 and c.memory[0x90]==1 and c.memory[0x8e]==32 and c.memory[0x95]==0
checks.append({'init_resets_combat':True})
print(json.dumps(checks,indent=2))
for joystick,direction in ((7,1),(11,0),(14,2),(13,3),(5,1),(6,1),(9,0),(10,0)):
 c,call=game();c.memory[0x90]=0;c.memory[0x86]=joystick;call('Combat');assert c.memory[0x94]==direction,(joystick,c.memory[0x94])
print('Cardinal/diagonal direction mapping: 8 cases passed')
