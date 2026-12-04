#!/usr/bin/env python3
"""Focused actual assembled code checks for the new gameplay, not a repeat
of prior multi-million-frame stress. Independent bitmap-derived body oracle."""
from pathlib import Path
import sys,json,re,random,collections,itertools
from py65.devices.mpu6502 import MPU
E=Path(sys.argv[1]).resolve();R=Path(__file__).resolve().parents[2];F=Path(sys.argv[2]).resolve()
src=(R/'development/r5/z7_phase.py').read_text().split('for mode in (0,64,128,192):')[0]
def env(path):
 ns={'__file__':str(R/'development/r5/z7_phase.py')}
 exec(src.replace("root=Path(__file__).resolve().parents[2]/'fullgame'","root=Path("+repr(str(path))+")"),ns)
 return ns
n=env(E/'candidate/fullgame');old=env(E/'base/fullgame')
M,S,rom=n['Mem'],n['S'],n['rom'];frame,setvine=n['frame'],n['setvine']
P=n['paths'];C=collections.Counter();maxos=maxvb=0;bad=[];worst={}
class Bus(M):
 def __init__(self):super().__init__();self.fire=128
 def __getitem__(self,a):
  if a==12:return self.fire
  return super().__getitem__(a)
 def __setitem__(self,a,v):
  if a==12:return
  return super().__setitem__(a,v)
def init(mode=0):
 m=Bus();m.m[0x282]=191|mode;m.phase('Game',3,'WaitOver',3);return m
def setp(m,**kw):
 for k,v in kw.items():m.set(k,v)
def bm(n,h,scale,flip):
 a=S[0]['Sprite'+str(n)]-0xf000
 return [sum(1<<(scale*i+j) for i in range(8) if q&(1<<(i if flip else 7-i)) for j in range(scale)) for q in rom[0][a:a+h]]
g={(i,f):bm(i,12,1,f) for i in range(3) for f in (0,1)}
mon={(p,f):bm(k,16,2,f) for p,k in enumerate((5,6,12)) for f in (0,1)}
def expected(my,dy,p,w,f,reflect):
 gy=my-dy;girl=g[(1+(p==1) if w else 0,f)];monster=mon[(p,reflect)]
 out=0
 for j,row in enumerate(girl):
  line=gy+j;a=line-my;z=(39 if line in (41,42) else (line-1)//2*2+1)-my
  v=((monster[a] if 0<=a<16 else 0)|(monster[z] if 1<=line<100 and 0<=z<16 else 0))<<1
  for dx in range(-12,3):
   if ((v<<dx) if dx>=0 else (v>>-dx))&row:out|=1<<(dx+12)
 return out
def read(n,i):return rom[1][S[1][n]-0xf000+i]
classes=collections.defaultdict(list)
for my in range(84):
 cl=read('CLClassY',my);classes[cl].append(my)
 for dy,p,w,f in itertools.product(range(-18,12),range(3),(0,1),(0,1)):
  a=read('CLClassOff',cl)+dy+18;v=read('CLMap0' if cl<8 else 'CLMap1',a)
  maskidx=read('CLVec'+str(p),v+2*w+f)
  actual=read('CLDictLo',maskidx)|(read('CLDictHi',maskidx)<<8)
  assert actual==expected(my,dy,p,w,f,0),(my,dy,p,w,f,actual)
  C['decoded_mask_cases']+=1
# Actual CPU dispatch for every class, dy, pose/walk/facing, dx, reflection;
# use one legal representative y for each class/relative row.
m=init();m.set('HP',1);m.set('HP',0,1);m.set('GirlX',48)
for cl,ys in classes.items():
 for dy in range(-18,12):
  my=next((v for v in ys if 0<=v-dy<=88),None)
  if my is None:continue
  for p,w,f,ref in itertools.product(range(3),(0,1),(0,1),(0,1)):
   ex=expected(my,dy,p,w,f,ref)
   setp(m,MonsterY=my,GirlY=my-dy,Tick=p*8,Walk=w,Facing=f*8,ChaseDir=ref)
   for dx in range(-12,3):
    m.set('MonsterX',48+dx)
    c=m.call('ToCollision',bank=3)
    assert bool(c.p&1)==bool(ex&(1<<(dx+12))),(cl,my,dy,p,w,f,ref,dx)
    C['body_cpu_cases']+=1
# Shared fast rect entry used by ShowAxeX; original RC2 physical clipping.
DX=[8,-8,0,0,6,6,-6,-6];DY=[2,2,12,-8,10,-6,10,-6];types=[8,8,9,10,7,7,7,7]
for x,y,a in itertools.product(range(97),range(89),range(8)):
 m=Bus();setp(m,GirlX=x,GirlY=y,SwingAim=a,ObjectFlip=64,ObjectMask=255)
 m.phase('ShowAxe',3,'Logic',1)
 ax=x+DX[a];ay=y+DY[a];empty=not(-7<=ax<=103 and -7<=ay<=99)
 assert (m.get('RectX')==255)==empty
 if empty:assert m.get('ObjectType')==255
 else:
  assert [m.get(k) for k in ('RectX','RectY','RectW','RectH')]==[max(0,ax),max(0,ay),min(104,ax+8)-max(0,ax)-1,min(100,ay+8)-max(0,ay)-1]
  assert m.get('ObjectType')==types[a] and m.get('ObjectX')==ax&255
  w=min(104,ax+8)-max(0,ax)
  valid=[j for j in range(8) if (j>=8-w if ax<0 else j<w)]
  mask=sum(1<<(j if a in (1,6,7) else 7-j) for j in valid if 28<=31+ax+j<=131)
  assert m.get('ObjectMask')==mask,(x,y,a,m.get('ObjectMask'),mask)
 C['axe_clip_cpu_cases']+=1
# Every independent full path pair can grow across the other. Renderer
# precomputed four masks must equal direct union of occupied columns.
def masks(cells):
 bits=[0]*40
 for x in cells:bits[x+7]=1
 z=[]
 for off in (0,20):
  b=bits[off:off+20];z += [sum(b[i]<<(i+4) for i in range(4)),sum(b[i+4]<<(7-i) for i in range(8)),sum(b[i+12]<<i for i in range(8))]
 assert z[0]==0 and z[5]==0
 return z[1:5]
for i,j in itertools.product(range(8),range(8,16)):
 m=init()
 for slot,k in enumerate((i,j)):
  setvine(m,slot,k,0)
 # Interleaved actual Grow calls, including previously forbidden overlaps.
 for step in range(max(len(P[i]),len(P[j]))):
  for o,k in enumerate((i,j)):
   if m.get('Length',o)<len(P[k]):
    m.set('Owner',o);m.call('Grow');assert m.get('Length',o)==min(step+1,len(P[k]))
    assert m.get('Timer',o) in (12,18)
    C['growth_steps']+=1
 assert m.get('Length')==len(P[i]) and m.get('Length',1)==len(P[j])
 shared=set(P[i])&set(P[j]);C['overlapping_pairs']+=bool(shared);C['shared_cells']+=len(shared)
 for door in range(4):
  m.set('PrepWall',2+16*door);m.set('DoorOpen',door&1);m.set('DoorOpen',door>>1,1)
  m.phase('PrepRows',0,'TopBand',2)
  for row in range(9):
   cols={x for x,y in set(P[i])|set(P[j]) if y==row+2}
   q=masks(cols);q[0]|=rom[0][S[0]['WallLeft']-0xf000+2+16*door+row];q[2]|=rom[0][S[0]['WallRightCode']-0xf000+2+16*door+row]
   actual=[m.m[S[0]['Mix'+str(k)]+row] for k in range(4)]
   assert actual==q,(i,j,door,row,actual,q)
   C['merged_row_masks']+=1
  # Restore independent state for next PrepRows (render scratch only).
 for x,y in shared:
  for k,v in [('RectX',x*4),('RectY',y*8),('RectW',0),('RectH',0)]:m.set(k,v)
  c=m.call('ToRect',bank=3);assert c.p&1 and m.get('HitOwner')==1
  C['shared_owner_priority']+=1
 if shared:
  before=m.get('Length')
  for hit in range(4):m.set('HitOwner',1);m.call('Cut')
  assert m.get('Length')==before and not m.get('Length',1)
  for x,y in shared:
   for k,v in [('RectX',x*4),('RectY',y*8),('RectW',0),('RectH',0)]:m.set(k,v)
   c=m.call('ToRect',bank=3);assert c.p&1 and m.get('HitOwner')==0
   C['shared_retained_after_cut']+=1
 C['full_path_pairs']+=1

# Check the optimized span routine on legal empty/partial/full prefix states.
# Deterministic diverse rectangle coordinates; direct independent cell oracle.
if 'GRNoPending' in S[3]:
 rng=random.Random(7414538)
 for i,j in itertools.product(range(8),range(8,16)):
  for l0,l1 in itertools.product((0,1,len(P[i])//2,len(P[i])),(0,1,len(P[j])//2,len(P[j]))):
   m=init()
   setvine(m,0,i,l0);setvine(m,1,j,l1)
   for k in range(8):
    x,y=rng.randrange(104),rng.randrange(100);w,h=rng.choice((1,8,9,10)),rng.choice((1,8,12,16,18))
    setp(m,RectX=x,RectY=y,RectW=w-1,RectH=h-1)
    matches=[(b,o) for o,(path,length) in enumerate(((P[i],l0),(P[j],l1))) for a,b in path[:length] if x<a*4+4 and x+w>a*4 and y<b*8+8 and y+h>b*8]
    c=m.call('ToRect',bank=3)
    assert bool(c.p&1)==bool(matches),(i,j,l0,l1,x,y,w,h)
    if matches:
     row=min(b for b,o in matches)
     assert m.get('HitOwner')==max(o for b,o in matches if b==row)
    C['optimized_rect_cases']+=1
# Axial two-step sweep against real midpoint, original final contact retained.
for joy,dx,dy in [(7,2,0),(11,-2,0),(13,0,2),(14,0,-2)]:
 for mx,my in itertools.product(range(36,51),range(24,56,2)):
  m=init();setp(m,GirlX=48,GirlY=42,HP=1,MonsterX=mx,MonsterY=my,ChaseDir=0,Tick=0,XFrac=255 if dx>0 else 0,YFrac=255 if dy>0 else 0)
  m.m[0x280]=(joy<<4)|15;m.call('MoveGirl',bank=3)
  assert (m.get('GirlX'),m.get('GirlY'))==(48+dx,42+dy)
  flag=bool(m.get('GRFlags' if 'GRFlags' in S[3] else 'Edges'));m.set('GirlX',48+dx//2);m.set('GirlY',42+dy//2);c=m.call('ToCollision',bank=3);assert flag==bool(c.p&1)
  m.set('GirlX',48+dx);m.set('GirlY',42+dy);c=m.call('ToCollision',bank=3)
  C['sweep_midpoint_cases']+=1;C['midpoint_only']+=flag and not bool(c.p&1)
# Actual speed distribution and HP identity for every RNG seed, min 0/12.
speed={}
for mode,minute in itertools.product((0,64),(0,12)):
 vals=[];oldvals=[]
 for seed in range(1,256):
  a=old['Mem']();a.m[0x282]=191|mode;a.set('Rand',seed);a.set('MinBin',minute);a.call('EnterMonster',bank=3,x=0)
  m=init(mode);setp(m,Rand=seed,MinBin=minute);m.call('EnterMonster',bank=3,x=0)
  assert m.get('HP')==a.get('HP') and m.get('Rand')==a.get('Rand')
  vals.append(m.get('Speed'));oldvals.append(a.get('Speed'))
  C['spawn_hp_rng_equivalence']+=1
 speed[str((mode,minute))]={'RC2': [min(oldvals),max(oldvals)],'G3':[min(vals),max(vals)]}
# Real movement per-axis through actual service cadence.
dist={}
for label,e in [('RC2',old),('G3',n)]:
 for mode,axis in itertools.product((0,64),(0,1)):
  m=e['Mem']();m.m[0x282]=191|mode;m.phase('Game',3,'WaitOver',3)
  m.set('Rand',17);m.call('EnterMonster',bank=3,x=0);m.set('MonsterX',10);m.set('MonsterY',10)
  m.set('GirlX',96 if axis==0 else 15);m.set('GirlY',12 if axis==0 else 88);m.set('ChaseDir',0 if axis==0 else 2)
  m.set('DoorTimer',255,1);m.set('Actor',0)
  for tick in range(1,33):
   m.set('Tick',tick)
   if label=='G3' or tick%2==0:m.call('MonsterStep',bank=3)
  dist[label+str((mode,axis))]={'speed_byte':m.get('Speed'),'distance':[m.get('MonsterX')-10,m.get('MonsterY')-10]}
# Door close applies exactly one +10 bonus; living slot stays alive and
# next wait uses closed schedule; no repeated bonus while touching.
for slot,mode in itertools.product((0,1),(0,64)):
 m=init(mode);setp(m,GirlX=96*slot,GirlY=44);m.set('DoorOpen',1,slot);m.set('HP',0,slot);m.set('DoorTimer',1,slot)
 m.call('DoorTouch',bank=3);assert not m.get('DoorOpen',slot) and m.get('DoorTimer',slot)==11
 m.call('DoorTouch',bank=3);assert m.get('DoorTimer',slot)==11
 C['door_bonus_cases']+=1
# Both record routes, held-fire rejection and release/repress.
for mode in (0,64):
 m=init(mode);setp(m,Dead=71,MinBin=2,SecBin=15,BestNormalMin=1,BestNormalSec=3,BestExpertMin=1,BestExpertSec=4)
 m.fire=0;m.phase('Game',3,'WaitOver',3)
 for i in range(5):m.phase('Game',3,'WaitOver',3)
 assert m.get('Dead')>=72;m.fire=128;m.phase('Game',3,'WaitOver',3);assert not m.get('PrevFire')
 m.fire=0;m.phase('Game',3,'WaitOver',3)
 assert m.get('Dead')==0 and m.get('RunMode')==mode
 assert (m.get('BestExpertMin'),m.get('BestExpertSec'))==((2,15) if mode else (1,4))
 assert (m.get('BestNormalMin'),m.get('BestNormalSec'))==((1,3) if mode else (2,15))
 C['restart_modes']+=1
# Actual attack kill -> nonlethal corpse, original anchor, new sound,
# corpse cannot block new spawn and live danger / axe has priority.
for slot,mode in itertools.product((0,1),(0,64)):
 m=init(mode);setp(m,GirlX=48,GirlY=42,Aim=0,Tick=0,PrevFire=0,Cool=0);m.set('HP',1,slot);m.set('MonsterX',55,slot);m.set('MonsterY',42,slot);m.set('ChaseDir',0,slot);m.set('DoorOpen',1,slot)
 m.call('Attack',bank=3)
 assert not m.get('HP',slot) and m.get('Stun',slot)==18 and m.get('SndA')==12 and m.m[0x15]==15 and m.m[0x17]==23
 assert m.get('DoorTimer',slot) in ((1,) if mode else (1,2))
 m.set('GirlX',60);m.call('ToCollision',bank=3); # carry tested below
 c=m.call('ToCollision',bank=3);assert not(c.p&1)
 m.set('Swing',0);m.set('MonDir',(slot-1)&255);m.phase('SelectRender',3,'Logic',1)
 assert m.get('ObjectType')==5 and m.get('ObjectX')==55 and m.get('ObjectY')==42 and m.get('ObjectMask')==60
 m.set('Stun',8,slot);m.set('MonDir',(slot-1)&255);m.phase('SelectRender',3,'Logic',1)
 assert m.get('ObjectMask')==24 and m.get('ObjectTint')==6
 m.set('Actor',slot);m.set('Tick',slot);m.set('DoorTimer',1,slot);m.call('MonsterStep',bank=3)
 assert m.get('HP',slot) and not m.get('Stun',slot)
 C['actual_kill_corpse_respawn']+=1
# Old exact 96 timing, plus new mature-overlap high-load movement and FIRE
# fixtures. Correct external INPT4 read vs REFP1 write separation.
def timed(m,tag):
 global maxos,maxvb
 before=bytes(m.m[128:256]);v,o=frame(m)
 if 'GRNoPending' in S[3]:
  # The first OS prepares pending transaction; next VBLANK completes it.
  v2,o2=frame(m);v,o=max(v,v2),max(o,o2)
 maxvb=max(maxvb,v);maxos=max(maxos,o)
 C[tag]+=1
 if o>worst.get(tag,{}).get('os',0):worst[tag]={'os':o,'vb':v,'ram':before.hex(),'joy':m.m[0x280],'switch':m.m[0x282],'fire':m.fire}
 if v>2600 or o>2150:
  C['budget_fail']+=1
  if len(bad)<30:bad.append({'tag':tag,'os':o,'vb':v,'ram':before.hex(),'joy':m.m[0x280],'switch':m.m[0x282],'fire':m.fire})
raw=(F/'timing.bin').read_bytes();assert len(raw)==96*117
for i in range(96):
 m=init(64);m.m[128:245]=raw[117*i:117*(i+1)];m.fire=0
 if 'GRFlags' in S[3]:m.set('GRFlags',0)
 timed(m,'old96')
for i,j,aim,fire in itertools.product(range(8),range(8,16),range(8),(0,128)):
 m=init(64);setvine(m,0,i,len(P[i]));setvine(m,1,j,len(P[j]))
 setp(m,GirlX=48,GirlY=42,Tick=(aim*8-1)&255,Aim=aim,SwingAim=aim,MinBin=99,SecBin=59,FrameCnt=59,XFrac=255,YFrac=255)
 for slot in (0,1):
  for k,v in [('MonsterX',50+slot*8),('MonsterY',36+slot*4),('HP',5),('Speed',249),('SpeedAcc',255),('DoorOpen',1),('DoorTimer',1),('Timer',1),('ChaseDir',slot)]:m.set(k,v,slot)
 m.m[0x280]=([7,11,13,14,5,6,9,10][aim]<<4)|15;m.fire=fire
 timed(m,'new_overlap_timing')
out={'counts':dict(C),'spawn_speed_bytes':speed,'actual_distance_32_frames':dist,'max_vblank':maxvb,'max_overscan':maxos,'phase_stats':dict(n['stats']),'worst':worst,'budget_witnesses':bad}
(E/'focused.json').write_text(json.dumps(out,indent=2));print('FOCUSED',json.dumps({k:v for k,v in out.items() if k not in ('worst','budget_witnesses')},indent=None),flush=True);assert not C['budget_fail'],bad[:3]
