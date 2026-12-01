"""Focused 6502 logic tests for The Cabin (bank 0); py65 1.2.0. Not a TIA/hardware emulator."""
from pathlib import Path
import re,json
from py65.devices.mpu6502 import MPU
root=Path(__file__).resolve().parents[1]
syms={m[1]:int(m[2],16) for l in (root/'build/bank0.sym').read_text().splitlines() if (m:=re.match(r'^(\w+)\s+([0-9a-f]{4})\s',l))}
MX,MY,ALIVE,TIMER,PHASE,OPEN,RAND,DOORPF=(syms[n] for n in ('MonsterX','MonsterY','HP','DoorTimer','RenderPhase','DoorOpen','Rand','DoorPF'))
OPEN_WAIT,CLOSED_WAIT,BONUS=syms['OpenWait'],syms['ClosedWait'],syms['CloseBonus']
DEAD,TICK,ATTACK,SWING,PLAYERX,PLAYERY,DIRECTION=(syms[n] for n in ('Dead','Tick','AttackDir','Swing','PlayerX','PlayerY','Direction'));FIRE=12
COOLDOWN=syms['Cooldown']
DOORX=(28,124)
def game(seed=0x5A):
 c=MPU(); c.memory[0xf000:0x10000]=(root/'build/bank0.bin').read_bytes()
 stats={}
 def call(name):
  c.sp=0xff;c.stPushWord(0x1ff);c.pc=syms[name];start=c.processorCycles;wsync=0
  fire=c.memory[FIRE]
  for _ in range(20000):
   if c.memory[c.pc]==0x85 and c.memory[c.pc+1]==0x02:wsync+=1
   c.step()
   # $0C reads INPT4 but writes REFP1 on real hardware; keep the input level stable.
   c.memory[FIRE]=fire
   if c.pc==0x200:
    stats['cycles']=c.processorCycles-start;stats['wsync']=wsync;return
  raise AssertionError('Subroutine did not return')
 c.memory[RAND]=seed
 call('InitCombat');c.memory[PLAYERX]=76;c.memory[PLAYERY]=90;c.memory[DIRECTION]=15;c.memory[FIRE]=128
 return c,call,stats
def frames_until(c,call,cond,limit):
 for f in range(1,limit+1):
  call('Combat')
  if cond():return f
 raise AssertionError('condition not reached')
def enter(c,call,slot):
 c.memory[TIMER+slot]=1;c.memory[TIMER+1-slot]=255;c.memory[TICK]=15;call('Combat')
 assert c.memory[ALIVE+slot]>=1
checks=[]

# Start: no monsters, both doors closed, independent long closed-door waits.
waits=set()
for seed in range(1,256,7):
 c,call,_=game(seed)
 assert c.memory[ALIVE]==0==c.memory[ALIVE+1] and c.memory[OPEN]==0==c.memory[OPEN+1]
 for d in (0,1):
  assert CLOSED_WAIT<=c.memory[TIMER+d]<=CLOSED_WAIT+46,c.memory[TIMER+d];waits.add(c.memory[TIMER+d])
 assert list(c.memory[DOORPF:DOORPF+9])==[c.memory[syms[f'DoorTable{i}']] for i in range(9)]
checks.append({'start_closed_no_monsters':True,'distinct_closed_waits':len(waits)})

# Timer expiry: door opens and its monster enters at the doorway at once.
for slot in (0,1):
 c,call,_=game();c.memory[PLAYERY]=60
 t=c.memory[TIMER+slot];c.memory[TIMER+1-slot]=255
 f=frames_until(c,call,lambda:c.memory[ALIVE+slot]>=1,16*256)
 assert c.memory[OPEN+slot]==1 and c.memory[MX+slot]==DOORX[slot] and c.memory[MY+slot]==90 and c.memory[ALIVE+1-slot]==0
 assert abs(f-16*t)<=16,(f,t)
 checks.append({'door':slot,'entered_after_frames':f,'timer_units':t,'door_open':1})

# One monster per door: timer is frozen while that door's monster lives.
c,call,_=game();c.memory[PLAYERY]=60;enter(c,call,0);t=c.memory[TIMER]
for _ in range(400):call('Combat')
assert c.memory[TIMER]==t and c.memory[ALIVE]>=1
checks.append({'timer_frozen_while_monster_alive':True})

# Kill with door open -> short wait; kill with door closed -> long wait.
for door_open in (1,0):
 for slot in (0,1):
  c,call,_=game();park=(slot,)
  c.memory[ALIVE+slot]=1;c.memory[OPEN+slot]=door_open;c.memory[MX+slot]=84;c.memory[MY+slot]=90
  c.memory[ATTACK]=1;c.memory[FIRE]=0;call('Combat')
  assert c.memory[ALIVE+slot]==0;w=c.memory[TIMER+slot]
  lo,hi=(OPEN_WAIT,OPEN_WAIT+15) if door_open else (CLOSED_WAIT,CLOSED_WAIT+46)
  assert lo<=w<=hi,(door_open,w)
  checks.append({'door':slot,'killed_with_door_open':door_open,'new_wait_units':w})

# Touching an open door closes it; running timer gets CloseBonus added once.
for slot in (0,1):
 c,call,_=game();c.memory[OPEN+slot]=1;c.memory[TIMER+slot]=30
 c.memory[PLAYERX]=DOORX[slot];c.memory[PLAYERY]=90;call('Combat')
 assert c.memory[OPEN+slot]==0 and c.memory[TIMER+slot]==30+BONUS,(c.memory[OPEN+slot],c.memory[TIMER+slot])
 assert list(c.memory[DOORPF:DOORPF+9])==[c.memory[syms[f'DoorTable{i}']] for i in range(9)]
 call('Combat');assert c.memory[TIMER+slot]==30+BONUS
 checks.append({'door':slot,'touch_closes':True,'timer_after_close':30+BONUS})
# Closing while the monster lives does not start the timer.
c,call,_=game();c.memory[ALIVE]=1;c.memory[OPEN]=1;c.memory[TIMER]=0;c.memory[MX]=124;c.memory[MY]=134
c.memory[PLAYERX]=28;c.memory[PLAYERY]=90;call('Combat');assert c.memory[OPEN]==0 and c.memory[TIMER]==0
checks.append({'close_with_live_monster_keeps_timer_inactive':True})
# Not touching: away from door rows or not at the wall.
for px,py in ((28,60),(28,110),(40,90)):
 c,call,_=game();c.memory[OPEN]=1;c.memory[PLAYERX]=px;c.memory[PLAYERY]=py;call('Combat');assert c.memory[OPEN]==1,(px,py)
checks.append({'no_close_out_of_reach':True})

# Door PF bytes follow the four door states.
for state in range(4):
 c,call,_=game();c.memory[OPEN]=state&1;c.memory[OPEN+1]=state>>1;c.memory[PLAYERY]=60;call('Combat')
 assert list(c.memory[DOORPF:DOORPF+9])==[c.memory[syms[f'DoorTable{i}']+state] for i in range(9)]
checks.append({'door_pf_states':4})

# Axe hits each live monster in all four directions.
for slot in (0,1):
 for direction,(mx,my) in enumerate(((61,90),(84,90),(78,75),(78,104))):
  c,call,_=game();c.memory[ALIVE+slot]=1;c.memory[ATTACK]=direction;c.memory[MX+slot]=mx;c.memory[MY+slot]=my;c.memory[FIRE]=0
  call('Combat');assert c.memory[ALIVE+slot]==0 and c.memory[DEAD]==0,(slot,direction)
checks.append({'hits_four_directions_both_slots':True})
# Held fire repeats.
c,call,_=game();c.memory[FIRE]=0;swings=[]
for f in range(50):
 call('Combat')
 if c.memory[SWING]==6:swings.append(f)
assert swings==[0,16,32,48],swings
checks.append({'held_fire_swing_frames':swings})
# Contact kills and freezes; reset restores the start state.
for slot in (0,1):
 c,call,_=game();c.memory[ALIVE+slot]=1;c.memory[MX+slot]=76;c.memory[MY+slot]=90;c.memory[FIRE]=0;call('Combat')
 assert c.memory[DEAD]==1
 skip={PHASE,RAND,DEAD,syms['ObjectPtr'],syms['ObjectPtr']+1,syms['ObjectX'],syms['ObjectOfs'],syms['KernelVec'],syms['KernelVec']+1,syms['FrameCnt'],syms['HudColor'],syms['SndA'],syms['SndB']}
 keep=[a for a in range(0x80,syms['RamEnd']) if a not in skip]
 before=[c.memory[a] for a in keep];call('Combat');assert before==[c.memory[a] for a in keep]
 call('InitCombat');assert c.memory[DEAD]==0 and c.memory[ALIVE]==0==c.memory[ALIVE+1] and c.memory[OPEN]==0==c.memory[OPEN+1]
checks.append({'contact_kills_freezes_and_reset':True})
# Render rotation with both monsters in.
c,call,_=game();c.memory[ALIVE]=c.memory[ALIVE+1]=1;c.memory[MX]=40;c.memory[MX+1]=110;c.memory[MY]=c.memory[MY+1]=50;phases=[]
for f in range(4):call('Combat');phases.append(c.memory[PHASE])
c.memory[FIRE]=0
for f in range(6):call('Combat');phases.append(c.memory[PHASE])
assert phases[:4] in ([1,0,1,0],[0,1,0,1]) and 4 in phases[4:],phases
checks.append({'render_phases':phases})
# Worst-case overscan: both monsters decide/move/full hit test, versus both doors entering + close.
worst=0
c,call,stats=game();c.memory[TICK]=15;c.memory[ATTACK]=1;c.memory[FIRE]=0
for d in (0,1):c.memory[ALIVE+d]=1;c.memory[MX+d]=100;c.memory[MY+d]=94
call('Combat');worst=max(worst,stats['cycles']+76*stats['wsync'])
c,call,stats=game();c.memory[TICK]=15;c.memory[TIMER]=c.memory[TIMER+1]=1;call('Combat');worst=max(worst,stats['cycles']+76*stats['wsync'])
c,call,stats=game();c.memory[TICK]=15;c.memory[OPEN]=1;c.memory[TIMER+1]=1;c.memory[PLAYERX]=28;call('Combat');worst=max(worst,stats['cycles']+76*stats['wsync'])
assert worst<34*64-76,worst
checks.append({'worst_case_combat_upper_bound_cycles':worst,'overscan_timer_cycles':34*64})

# Monster stats: HP 1-5 with 4-5 rare at 00:xx; speed below the girl (256 = 1 px/frame).
SPEED,STUN=syms['Speed'],syms['Stun']
hp_counts=[0]*6;speeds=[]
for seed in range(1,256):
 c,call,_=game(seed);enter(c,call,0);hp_counts[c.memory[ALIVE]]+=1;speeds.append(c.memory[SPEED])
assert hp_counts[0]==0 and all(hp_counts[1:6]) is not None and hp_counts[1]>hp_counts[3]>hp_counts[4]+hp_counts[5],hp_counts
assert max(speeds)<256 and min(speeds)>=64,(min(speeds),max(speeds))
late_hp=[0]*6;late_speeds=[]
for seed in range(1,256):
 c,call,_=game(seed);c.memory[syms['MinBin']]=20;enter(c,call,0);late_hp[c.memory[ALIVE]]+=1;late_speeds.append(c.memory[SPEED])
assert sum(i*n for i,n in enumerate(late_hp))>sum(i*n for i,n in enumerate(hp_counts)) and late_hp[1]>0 and max(late_speeds)<256
assert sum(late_speeds)>sum(speeds)
checks.append({'hp_counts_at_start':hp_counts[1:],'hp_counts_at_20min':late_hp[1:],'speed_range_start':[min(speeds),max(speeds)],'speed_range_20min':[min(late_speeds),max(late_speeds)]})
# A non-lethal hit pushes the monster 3 px away and stuns it; one target per swing.
c,call,_=game();c.memory[ALIVE]=3;c.memory[ATTACK]=1;c.memory[MX]=84;c.memory[MY]=90;c.memory[FIRE]=0
call('Combat');assert c.memory[ALIVE]==2 and c.memory[MX]==84 and c.memory[STUN]==8,(c.memory[ALIVE],c.memory[MX],c.memory[STUN])
xs=[]
for _ in range(6):call('Combat');xs.append(c.memory[MX])
assert xs[:3]==[85,86,87] and xs[3:]==[87,87,87] and c.memory[ALIVE]==2,(xs,'push 1 px/frame for 3 frames, no second hit')
checks.append({'knockback_px':3,'stun_frames':8,'one_hit_per_swing':True})
# Two monsters in the axe area: only one is hit.
c,call,_=game();c.memory[ALIVE]=c.memory[ALIVE+1]=1;c.memory[ATTACK]=1
for d in (0,1):c.memory[MX+d]=84;c.memory[MY+d]=90
c.memory[FIRE]=0;call('Combat');assert (c.memory[ALIVE],c.memory[ALIVE+1]).count(0)==1
checks.append({'one_target_with_two_monsters':True})
# Difficulty A (SWCHB bit 6 set) shortens door waits.
for door_open,(lo,hi) in ((1,(15,25)),(0,(52,83))):
 c,call,_=game();c.memory[0x282]=0x40|0x0B;c.memory[ALIVE]=1;c.memory[OPEN]=door_open;c.memory[MX]=84;c.memory[MY]=90;c.memory[ATTACK]=1;c.memory[FIRE]=0
 call('Combat');assert lo<=c.memory[TIMER]<=hi,(door_open,c.memory[TIMER])
checks.append({'expert_open_wait_units':'15-25','expert_closed_wait_units':'52-83'})
print(json.dumps(checks,indent=1))
for joystick,direction in ((7,1),(11,0),(14,2),(13,3),(5,1),(6,1),(9,0),(10,0)):
 c,call,_=game();c.memory[DIRECTION]=joystick;call('Combat');assert c.memory[ATTACK]==direction,(joystick,c.memory[ATTACK])
print('Cardinal/diagonal direction mapping: 8 cases passed')
