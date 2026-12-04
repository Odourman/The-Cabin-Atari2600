#!/usr/bin/env python3
"""Small, targeted gameplay CPU tests (no TIA simulation claim)."""
from pathlib import Path
import sys,json,re,random,collections,itertools
from py65.devices.mpu6502 import MPU
E=Path(sys.argv[1]).resolve();stage=int(sys.argv[2]);R=Path(__file__).resolve().parents[2]
src=(R/'development/r5/z7_phase.py').read_text().split('for mode in (0,64,128,192):')[0]
def env(path):
 ns={'__file__':str(R/'development/r5/z7_phase.py')}
 exec(src.replace("root=Path(__file__).resolve().parents[2]/'fullgame'","root=Path("+repr(str(path))+")"),ns)
 return ns
C=collections.Counter();results={};errors=[]
for label,d in [('base',E/'base/fullgame'),('candidate',E/'candidate/fullgame')]:
 n=env(d);M,S,frame,setvine=n['Mem'],n['S'],n['frame'],n['setvine']
 def init(mode=0):
  m=M();m.m[0x282]=191|mode;m.phase('Game',3,'WaitOver',3);return m
 # Actual ordinary Game logic movement for 32 iterations on an empty floor.
 for mode,joy,rank in itertools.product((0,64),(7,5),(0,1)):
  m=init(mode);m.set('GirlX',10 if not rank else 44);m.set('GirlY',10 if not rank else 40)
  if rank:
   p=next((k,i) for k,p in enumerate(n['paths'][:8]) for i,q in enumerate(p) if q==(13,5))
   setvine(m,0,p[0],p[1]+1);m.set('GirlX',50);m.set('GirlY',40)
  for slot in (0,1):m.set('DoorTimer',255,slot)
  x,y=m.get('GirlX'),m.get('GirlY')
  m.m[0x280]=(joy<<4)|15;m.m[12]=128
  for i in range(32 if not rank else 16):m.call('MoveGirl',bank=3)
  results[label+'_movement_'+str((mode,joy,rank))]=[m.get('GirlX')-x,m.get('GirlY')-y]
 # Open/closed waits measured in tick units for exact routine.
 for mode,opened in itertools.product((0,64),(0,1)):
  vals=[]
  for seed in range(1,256):
   m=init(mode);m.set('DoorOpen',opened);m.set('Rand',seed);m.call('SetDoorWait',bank=3,x=0);vals.append(m.get('DoorTimer'))
  results[label+'_door_'+str((mode,opened))]=[min(vals),max(vals)]
 # FIRE held from death cannot restart; release then press; records preserved.
 m=init();m.set('Dead',71);m.set('MinBin',2);m.set('SecBin',15);m.m[12]=0
 m.phase('Game',3,'WaitOver',3);assert m.get('Dead')==72
 for i in range(4):m.phase('Game',3,'WaitOver',3)
 assert m.get('Dead')>=72
 m.m[12]=128;m.phase('Game',3,'WaitOver',3);m.m[12]=0;m.phase('Game',3,'WaitOver',3)
 if label=='candidate':
  assert m.get('Dead')==0 and m.get('BestNormalMin')==2 and m.get('BestNormalSec')==15
  C['fire_restart_pass']+=1
 # Natural input-driven model, plus maximum full-rank states for all pairings.
 rng=random.Random(7414537)
 for mode in (0,64):
  m=init(mode);dead=0;prev=0;cnt=collections.Counter();maxvb=maxos=0
  for i in range(900):
   m.m[0x280]=(rng.choice([15,7,11,13,14,5,6,9,10])<<4)|15
   m.m[12]=0 if (dead>80 or rng.randrange(3)==0) else 128
   if label=='base' and dead>90:m.m[0x282]=190|mode
   else:m.m[0x282]=191|mode
   before=bytes(m.m[128:256]);vb,os=frame(m);maxvb=max(maxvb,vb);maxos=max(maxos,os)
   cnt['frames']+=1;cnt['budget_fail']+=vb>2600 or os>2150
   cnt['dead_entries']+=m.get('Dead')==1 and prev!=1
   cnt['two_live']+=bool(m.get('HP') and m.get('HP',1))
   cnt['max_cuts']=max(cnt['max_cuts'],m.get('Cuts'))
   cnt['max_growth']=max(cnt['max_growth'],m.get('Growth'))
   cnt['max_hits']=max(cnt['max_hits'],m.get('MonsterHits'))
   prev=m.get('Dead');dead=dead+1 if prev else 0
   if vb>2600 or os>2150:
    if len(errors)<20:errors.append({'label':label,'mode':mode,'frame':i,'ram':before.hex(),'vb':vb,'os':os})
  results[label+'_natural_'+str(mode)]={'counts':dict(cnt),'max_vblank':maxvb,'max_overscan':maxos}
  C[label+'_natural_budget_fail']+=cnt['budget_fail']
 # Targeted mature vines, two monsters, pressed fire; no volume campaign.
 for i,j,aim in itertools.product(range(8),range(8,16),range(8)):
  m=init(64);t=n['j']['thresholds'][i*8+j-8]
  if stage>=2 and label=='candidate':na,nb=len(n['paths'][i]),len(n['paths'][j])
  else:na=max(range(len(t)),key=lambda a:a+t[a]);nb=t[na]
  setvine(m,0,i,na);setvine(m,1,j,nb)
  for k,v in [('GirlX',48),('GirlY',42),('Tick',aim*8-1&255),('Aim',aim),('SwingAim',aim),('MinBin',99),('SecBin',59),('FrameCnt',59)]:m.set(k,v)
  for slot in (0,1):
   for k,v in [('MonsterX',50+slot*8),('MonsterY',36+slot*4),('HP',5),('Speed',240),('SpeedAcc',255),('DoorOpen',1),('DoorTimer',1),('Timer',1),('ChaseDir',slot)]:m.set(k,v,slot)
  m.m[12]=0
  before=bytes(m.m[128:256]);vb,os=frame(m)
  C[label+'_directed']+=1;C[label+'_directed_budget_fail']+=vb>2600 or os>2150
  C[label+'_max_os']=max(C[label+'_max_os'],os);C[label+'_max_vb']=max(C[label+'_max_vb'],vb)
  if vb>2600 or os>2150:
   if len(errors)<20:errors.append({'label':label,'pair':[i,j],'aim':aim,'ram':before.hex(),'vb':vb,'os':os})
 results[label+'_phase_stats']=dict(n['stats'])
out={'stage':stage,'counts':dict(C),'measurements':results,'first_budget_witnesses':errors}
(E/'gameplay-cpu.json').write_text(json.dumps(out,indent=2));print('GR_CPU',json.dumps(out),flush=True)
assert C['candidate_natural_budget_fail']==C['candidate_directed_budget_fail']==0
