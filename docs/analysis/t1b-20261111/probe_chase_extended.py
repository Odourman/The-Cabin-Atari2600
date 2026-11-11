"""Bounded CPU fixture using existing original banks. Not a reset-reachable-play claim."""
from pathlib import Path
from collections import deque
import re,json,hashlib
from py65.devices.mpu6502 import MPU
from t1b_model import ROOT,REF,D,t1
occupied_rows=t1.occupied_rows;components=t1.components;direct_components=t1.direct_components
build=REF/'inputs/original/build'
def symbols(n):return {m[1]:int(m[2],16) for l in (build/f'bank{n}.sym').read_text().splitlines() if(m:=re.match(r'^(\w+)\s+([0-9a-f]{4})',l))}
a0,a2=symbols(0),symbols(2);banks=[(build/f'bank{n}.bin').read_bytes() for n in (0,2)];m=MPU()
def put(n,value,i=0):m.memory[a2.get(n,a0.get(n))+i]=value
def get(n,i=0):return m.memory[a2.get(n,a0.get(n))+i]
def bank(i):m.memory[0xf000:0x10000]=banks[i]
def call2(label,x=0,a=None):
 bank(1);m.x=x
 if a is not None:m.a=a
 m.sp=255;m.stPushWord(0x1ff);m.pc=a2[label]
 for _ in range(30000):
  m.step()
  if m.pc==0x200:return
 raise AssertionError(label)
# Synthetic static terrain fixture, constructed through real TryGrow, no monster obstruction.
put('TipRow',255,0);put('TipRow',255,1);put('CutCell',255,0);put('CutCell',255,1)
for v,count in ((0,5),(1,1)):
 for _ in range(count):
  put('Rand',2);call2('TryGrow',v)
assert get('TipRow')==4 and get('TipRow',1)==9
put('PlayerX',96);put('PlayerY',62);put('MonsterX',64);put('MonsterY',62);put('HP',5);put('Speed',127);put('ChaseDir',0);put('DoorOpen',1);put('DoorTimer',100,1);put('Direction',15);put('Rand',1)
m.memory[0x0c]=0x80
trace=[];cycle=None;seen={}
for frame in range(1536):
 put('V0',get('MonsterX'));put('V1',get('MonsterY'));d=get('ChaseDir');call2('DirStrip',0,d);put('MonsterBlock',m.a)
 bank(0);m.pc=a0['Combat'];m.sp=255
 for _ in range(30000):
  m.step()
  if m.pc==a0['RenderStart']:break
 else:raise AssertionError('Combat return boundary not reached')
 assert not get('Dead');assert get('HP')==5 and get('HP',1)==0
 state=(get('MonsterX'),get('MonsterY'),get('ChaseDir'),get('SpeedAcc'),get('Tick')&15,get('MonsterBlock'))
 if state in seen and cycle is None:cycle={'first_update':seen[state],'repeat_update':frame+1,'period_updates':frame+1-seen[state],'state':state}
 seen[state]=frame+1
 trace.append({'update':frame+1,'x':get('MonsterX'),'y':get('MonsterY'),'dir':get('ChaseDir'),'speed_acc':get('SpeedAcc'),'tick':get('Tick'),'block':get('MonsterBlock'),'rand':get('Rand'),'other_door_timer':get('DoorTimer',1)})
rects=[(80,y,84,y+8) for y in (46,54,62,70,78,138)];topology,labels=components(occupied_rows(rects));assert sorted(topology['component_sizes'])==direct_components(rects)
free=occupied_rows(rects);start=(64,62);goal=(96,62);q=deque([(start,0)]);seenp={start};distance=None
while q:
 p,d=q.popleft()
 if p==goal:distance=d;break
 for dx,dy in D:
  x,y=p[0]+dx,p[1]+dy
  if 28<=x<=124 and 46<=y<=134 and free[y-46]>>(x-28)&1 and (x,y) not in seenp:seenp.add((x,y));q.append(((x,y),d+1))
assert distance is not None and max(t['x'] for t in trace)<96
result={'scope':'Actual old Combat/DirStrip CPU fixture on synthetically initialized static terrain; no native TIA/RIOT timing or full-game reachability proof. Rand is only forced during fixture terrain construction, not during the 1536 chase updates.','rom_sha256':hashlib.sha256((build/'TheCabin_NTSC_F6.bin').read_bytes()).hexdigest(),'body':[8,12],'top_vine_legacy_cells':[[8,r] for r in range(5)],'other_vine_legacy_cells':[[8,9]],'monster_start':start,'girl_fixed_goal':goal,'monster_HP':5,'monster_speed':127,'updates':1536,'terrain_component_sizes':topology['component_sizes'],'cardinal_shortest_path_pixels':distance,'goal_reached':False,'observed_x_range':[min(t['x'] for t in trace),max(t['x'] for t in trace)],'observed_y_range':[min(t['y'] for t in trace),max(t['y'] for t in trace)],'steering_subsystem_cycle':cycle,'cycle_ignores_other_world_state':True,'trace':trace}
# Compare two complete repeated steering intervals and provide a geometric reference route.
key=lambda t:(t['x'],t['y'],t['dir'],t['speed_acc'],t['tick']&15,t['block'])
assert all(key(trace[i])==key(trace[i+512]) for i in range(271,1024))
pairs=[]
for a,b in ((272,784),(784,1296)):
 assert key(trace[a-1])==key(trace[b-1]);pairs.append({'from_update':a,'to_update':b,'movement_key':key(trace[a-1]),'Rand_before':trace[a-1]['rand'],'Rand_after':trace[b-1]['rand'],'other_timer_before':trace[a-1]['other_door_timer'],'other_timer_after':trace[b-1]['other_door_timer']})
parent={start:None};q=deque([start])
while q:
 p=q.popleft()
 if p==goal:break
 for dx,dy in D:
  x,y=p[0]+dx,p[1]+dy
  if 28<=x<=124 and 46<=y<=134 and free[y-46]>>(x-28)&1 and (x,y) not in parent:parent[x,y]=p;q.append((x,y))
route=[];p=goal
while p is not None:route.append(p);p=parent[p]
route.reverse();assert len(route)-1==80
result.update({'repeated_steering_intervals':pairs,'paired_updates_verified':753,'reference_cardinal_route':route,'reference_route_is_an_oracle_not_new_monster_AI':True,'all_non_steering_world_fields_are_not_claimed_periodic':True})
(ROOT/'results/chase_extended.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='trace'},indent=2))
