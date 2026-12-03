#!/usr/bin/env python3
"""Live callsite + actual assembled whole CPU phase tests. No TIA simulation claim."""
from pathlib import Path
from py65.devices.mpu6502 import MPU
import sys, re, json, collections, itertools, random, subprocess, hashlib, functools
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(sys.argv[1]).resolve()
# Approved geometry oracle from frozen baseline, not candidate data.
sys.argv=[str(ROOT/'development/collision_lab/bench.py'),str(ROOT/'fullgame/build'),str(OUT/'oracle')]
ns={};exec((ROOT/'development/collision_lab/bench.py').read_text().split('def build_variant(')[0],ns)
oracle=ns['oracle']; I=ns['I']; ctx=ns['ctx']; rng=random.Random(462026)
def sym(p):return {m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',p.read_text(),re.M)}
class Mem:
 def __init__(self,rom):
  self.m=bytearray(65536);self.rom=rom;self.bank=3;self.low=256;self.writes=set()
  self.m[0x280]=self.m[0x282]=255;self.m[12]=128
 def __getitem__(self,a):
  if 0xfff6<=a<=0xfff9:self.bank=a-0xfff6
  if a>=0xf000:return self.rom[self.bank*4096+(a&4095)]
  if 0x180<=a<=0x1ff:a-=256
  return self.m[a]
 def __setitem__(self,a,v):
  if 0x180<=a<=0x1ff:
   a-=256;self.low=min(a,self.low);assert a>=0xf5,(hex(a),'stack')
  self.m[a]=v;self.writes.add(a)
def call(m,s,k,x=0):
 a=s[k];m.bank=3;m.m[0x200:0x204]=bytes([0x20,a&255,a>>8,0]);c=MPU(memory=m,pc=0x200);c.x=x;c.sp=255;m.low=256;m.writes.clear()
 while c.pc!=0x203:
  c.step();assert c.processorCycles<10000,(k,hex(c.pc))
 assert m.bank==3 and c.sp==255,(k,m.bank,c.sp)
 return c
@functools.lru_cache(None)
def expected_mask(kind,c,my,dy):
 i,r=oracle(c,my,dy)
 if kind=='A':v=i
 elif kind=='B':v=i|r
 elif 24<=my<38:
  v=0
  for y in range(24,38):
   a,b=oracle(c,y,dy);v|=a|b
 else:v=I[c].get(dy,0)|(I[c].get(dy+1,0) if not my%2 else 0)
 return v
def expected(kind,c,my,dy,dx):
 return -12<=dx<=2 and bool(expected_mask(kind,c,my,dy)&(1<<(dx+12)))
def prep(m,s,gx,gy,mx,my,slot,tick,walk,face,flip):
 m.m[0x80:0xf5]=bytes(0x75);m.m[0x280]=m.m[0x282]=255;m.m[12]=0
 for k,v in [('GirlX',gx),('GirlY',gy),('Tick',tick),('Walk',walk),('Facing',8*face)]:m.m[s[k]]=v
 for k,v in [('HP',2),('MonsterX',mx),('MonsterY',my),('ChaseDir',flip)]:m.m[s[k]+slot]=v
def record(stats,key,c,m):
 stats[key]=max(stats.get(key,0),c.processorCycles);stats['max_stack']=max(stats.get('max_stack',0),256-m.low if m.low<256 else 0)
def mask_ctx(p,w,f):return p*4+w*2+f
DX=(8,-8,0,0,6,6,-6,-6);DY=(2,2,12,-8,10,-6,10,-6)
results={}
for kind in 'ABC':
 d=OUT/kind; romfile=d/('TheCabin_CL1'+kind+'.bin')
 if not romfile.exists():continue
 rom=romfile.read_bytes();s=sym(d/'fullgame/build/bank3.sym');m=Mem(rom);stats=collections.Counter();errors=[];geo=collections.Counter()
 # Full normalized body geometry with both reflection directions/slots rotated.
 for p,w,f,my,dy,dx in itertools.product(range(3),range(2),range(2),range(84),range(-18,12),range(-13,4)):
  gy=my-dy
  if not 0<=gy<=88:continue
  flip=(my+dx+dy)&1;slot=(my+dy)&1;gx=48
  actualdx=-dx-10 if flip else dx;mx=gx+actualdx
  prep(m,s,gx,gy,mx,my,slot,p*8,w,f^flip,flip)
  want=expected(kind,mask_ctx(p,w,f),my,dy,dx)
  c=call(m,s,'Contact');got=bool(m.m[s['Dead']]);record(stats,'body_cycles',c,m)
  stats['body_cases']+=1
  if got!=want:
   stats['body_mismatch']+=1
   if len(errors)<20:errors.append(['body',p,w,f,my,dy,dx,want,got])
  if -12<=dx<=2:
   i,r=oracle(mask_ctx(p,w,f),my,dy);bit=1<<(dx+12);old=-15<=dy<12
   geo['body_old_fp']+=old and not bool(r&bit);geo['body_new_fp']+=want and not bool(r&bit);geo['body_new_fn']+=not want and bool(r&bit);geo['body_outside']+=want and not old
 # Exact live Fire calls, all directions, edges, phases and both slots.
 for k in range(50000):
  aim=k%8;gx=rng.randrange(97);gy=rng.randrange(89);p=(k//8)%3;flip=(k//24)%2;slot=(k//48)%2
  ax=gx+DX[aim];ay=gy+DY[aim];mx=max(0,min(88,ax+rng.randrange(-16,7)));my=max(0,min(83,ay+rng.randrange(-20,11)))
  prep(m,s,gx,gy,mx,my,slot,p*8,0,0,flip)
  m.m[s['Aim']]=aim
  dx=mx-ax;dy=my-ay
  if flip:dx=-dx-10
  want=expected(kind,12+p,my,dy,dx)
  c=call(m,s,'Fire');got=m.m[s['HP']+slot]==1;record(stats,'axe_cycles',c,m)
  stats['axe_cases']+=1
  if got!=want:
   stats['axe_mismatch']+=1
   if len(errors)<20:errors.append(['axe',aim,gx,gy,mx,my,p,flip,want,got])
  if got:
   assert m.m[s['MonsterHits']]==1 and m.m[s['SndA']]==4 and m.m[s['Stun']+slot]==10
  assert m.m[s['Swing']]==6 and m.m[s['Cool']]==14
 # both slots active; exact original priority 1 then 0, even if not selected.
 for _ in range(5000):
  gx,gy=48,42;p=rng.randrange(3);w=rng.randrange(2);f=rng.randrange(2)
  pos=[(gx+rng.randrange(-13,4),gy+rng.randrange(-18,12),rng.randrange(2)) for i in range(2)]
  prep(m,s,gx,gy,*pos[0][:2],0,p*8,w,f,pos[0][2])
  for k,v in [('HP',2),('MonsterX',pos[1][0]),('MonsterY',pos[1][1]),('ChaseDir',pos[1][2])]:m.m[s[k]+1]=v
  want=False
  for mx,my,flip in pos:
   dx=mx-gx;dx=-dx-10 if flip else dx
   want|=expected(kind,mask_ctx(p,w,f^flip),my,my-gy,dx)
  c=call(m,s,'Contact');got=bool(m.m[s['Dead']]);record(stats,'two_body_cycles',c,m);stats['two_body_cases']+=1
  if got!=want:stats['two_body_mismatch']+=1
 # Use existing actual whole-phase executor, not the legacy rectangle oracle.
 # Reuse its random, door, late-game and sprite guard tests; output even if a deadline fails.
 script=(ROOT/'development/r5/z7_phase.py').read_text().replace("root=Path(__file__).resolve().parents[2]/'fullgame'","root=Path("+repr(str(d/'fullgame'))+")")
 (d/'phase.py').write_text(script)
 with (d/'phase.log').open('w') as f:
  p=subprocess.run(['python3',str(d/'phase.py')],cwd=d,stdout=f,stderr=subprocess.STDOUT)
 stats['phase_exit']=p.returncode
 # Additional adversarial live Game phase with two near actors, fire, actual long vine prefixes.
 phaseprefix=script.split('for mode in (0,64,128,192):')[0]
 env={};exec(phaseprefix,env); frame=env['frame']; PM=env['Mem'];setvine=env['setvine'];cat=env['j'];phase_stats=env['stats']
 worst=[];near=0
 for pair in [(0,8),(2,10),(4,12),(6,14)]:
  i,k=pair; t=cat['thresholds'][i*8+k-8];na=max(range(len(t)),key=lambda a:a+t[a]);nb=t[na]
  for aim,dx,dy,p in itertools.product(range(8),range(-12,3,3),range(-18,12,4),range(3)):
   mm=PM();mm.phase('Game',3,'WaitOver',3);setvine(mm,0,i,na);setvine(mm,1,k,nb)
   for key,val in [('GirlX',48),('GirlY',42),('Tick',p*8-1&255),('Aim',aim),('Facing',0),('PrevFire',0),('Cool',0),('Swing',0),('DoorOpen',1),('DoorOpen',1)]:mm.set(key,val)
   for slot in (0,1):
    for key,val in [('MonsterX',48+dx),('MonsterY',42+dy),('HP',5),('Speed',0),('SpeedAcc',0),('Stun',0),('ChaseDir',slot),('DoorOpen',1),('DoorTimer',255),('Timer',1)]:mm.set(key,val,slot)
   mm.m[12]=0;mm.m[0x280]=255
   before=bytes(mm.m[128:256]).hex();vb,ov=frame(mm);near+=1
   worst.append((ov,vb,before,aim))
 worst.sort(reverse=True)
 (d/'near-hinge.json').write_text(json.dumps({'cases':near,'stats':dict(phase_stats),'worst':worst[:10]},indent=2))
 stats['near_hinge_cases']=near;stats['near_max_overscan']=phase_stats['max_overscan_timer_to_first_read'];stats['near_max_vblank']=phase_stats['max_vblank_timer_to_first_read'];stats['near_overscan_over2150']=phase_stats['overscan_over2150']
 result={'variant':kind,'stats':dict(stats),'geometry':dict(geo),'errors':errors}
 (d/'live-results.json').write_text(json.dumps(result,indent=2));print('LIVE',json.dumps(result),flush=True)
 results[kind]=result
(OUT/'live-summary.json').write_text(json.dumps(results,indent=2))
assert len(results)==3 and all(not any(v['stats'].get(k,0) for k in ('body_mismatch','axe_mismatch','two_body_mismatch','phase_exit','near_overscan_over2150')) for v in results.values()),'integrated semantic/timing gate failed'
