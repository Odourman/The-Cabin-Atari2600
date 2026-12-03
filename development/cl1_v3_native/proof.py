#!/usr/bin/env python3
"""Paired actual 6502 old/new proof and independent geometry. Full normalized
body/axe domains (plus mirrored actors), all 8 clipped axes and exact rank ABI."""
from pathlib import Path
import sys,json,collections,itertools,random,functools,re,hashlib
ROOT=Path(__file__).resolve().parents[2];E=Path(sys.argv[1]).resolve()
sys.argv=[str(ROOT/'development/collision_lab/bench.py'),str(ROOT/'fullgame/build'),str(E/'oracle')]
ns={};exec((ROOT/'development/collision_lab/bench.py').read_text().split('def build_variant(')[0],ns);oracle=ns['oracle'];ctx=ns['ctx']
from py65.devices.mpu6502 import MPU
def sym(d):return [{m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(d/'build'/f'bank{i}.sym').read_text(),re.M)} for i in range(4)]
class Mem:
 def __init__(self,d):
  self.S=sym(d);self.rom=(d/'build/TheCabin_NTSC_F6.bin').read_bytes();self.m=bytearray(65536);self.bank=3;self.writes=set();self.hotspots=[];self.low=256
 def __getitem__(self,a):
  if 0xfff6<=a<=0xfff9:self.bank=a-0xfff6;self.hotspots.append(a)
  if a>=0xf000:return self.rom[self.bank*4096+(a&4095)]
  if 0x180<=a<=0x1ff:a-=256
  return self.m[a]
 def __setitem__(self,a,v):
  if 0x180<=a<=0x1ff:
   a-=256;self.low=min(self.low,a);assert a>=0xf5
  self.m[a]=v;self.writes.add(a)
 def put(self,k,v,i=0):self.m[self.S[3][k]+i]=v&255
 def get(self,k,i=0):return self.m[self.S[3][k]+i]
 def call(self,k,bank=3,x=0):
  a=self.S[bank][k];self.bank=bank;self.m[0x200:0x204]=bytes([0x20,a&255,a>>8,0]);c=MPU(memory=self,pc=0x200);c.x=x;c.sp=255;self.low=256;self.writes.clear();self.hotspots.clear()
  while c.pc!=0x203:
   c.step();assert c.processorCycles<10000,(k,c.pc)
  assert c.sp==255 and self.bank==bank,(k,self.bank)
  return bool(c.p&1),c.x,c.processorCycles
old=Mem(E/'v2/fullgame');new=Mem(E/'B/fullgame');stats=collections.Counter();maxima=collections.Counter()
def setup(gx,gy,mx,my,slot,tick,walk,face,flip,aim=0):
 old.m[128:256]=bytes(128)
 for k,v in [('GirlX',gx),('GirlY',gy),('Tick',tick),('Walk',walk),('Facing',8*face),('Aim',aim)]:old.put(k,v)
 for k,v in [('HP',2),('MonsterX',mx),('MonsterY',my),('ChaseDir',flip)]:old.put(k,v,slot)
 new.m[128:256]=old.m[128:256]
@functools.lru_cache(None)
def union(c,y,dy):
 i,r=oracle(c,y,dy);return i|r
def paired(k,want,slot,tag):
 for m,name in [(old,'v2'),(new,'v3')]:
  entry=k
  if name=='v3' and k=='CLAxeGroup':
   m.call('CLAttackRect')
   if m.get('RectX')!=255:
    entry='CLAxePrepared';stats['prepared_axe_cases']+=1
  got,x,cy=m.call(entry)
  assert got==want and (not got or x==slot),(tag,name,got,want,x,slot)
  assert m.writes<=set(range(0xa2,0xa7))|set(range(0xf5,0x100)),(tag,name,m.writes)
  if k=='ToCollision':assert m.hotspots==[0xfff7,0xfff9],(name,m.hotspots)
  maxima[name+'_'+tag]=max(maxima[name+'_'+tag],cy)
  maxima[name+'_stack']=max(maxima[name+'_stack'],256-m.low if m.low<256 else 0)
 stats[tag]+=1
# Exact body model 425340 domain, independently rotated reflection and slot.
for c,my,dy in itertools.product(range(12),range(84),range(-18,12)):
 gy=my-dy
 if not 0<=gy<=88:continue
 p,w,f=c//4,c//2%2,c%2;mask=union(c,my,dy)
 for dx in range(-12,3):
  flip=(my+dy+dx)&1;slot=(my+dy)&1;gx=48;mx=gx+(-dx-10 if flip else dx)
  tick=24 if p==1 and (my+dx)&1 else p*8
  setup(gx,gy,mx,my,slot,tick,w,f^flip,flip)
  paired('ToCollision',bool(mask&(1<<(dx+12))),slot,'body')
assert stats['body']==425340,stats
DX=(8,-8,0,0,6,6,-6,-6);DY=(2,2,12,-8,10,-6,10,-6)
for p,my,dy in itertools.product(range(3),range(84),range(-18,8)):
 ay=my-dy
 if not -8<=ay<=100:continue
 aims=[a for a in range(8) if 0<=ay-DY[a]<=88]
 if not aims:continue
 mask=union(12+p,my,dy)
 for dx in range(-12,3):
  aim=aims[(my+dy+dx)%len(aims)];gx=48;gy=ay-DY[aim];ax=gx+DX[aim];flip=(my+dy+dx)&1;slot=(my+dy)&1;mx=ax+(-dx-10 if flip else dx)
  tick=24 if p==1 and (my+dx)&1 else p*8
  setup(gx,gy,mx,my,slot,tick,0,0,flip,aim);paired('CLAxeGroup',bool(mask&(1<<(dx+12))),slot,'axe')
assert stats['axe']==98235,stats
for gx,gy,aim in itertools.product(range(97),range(89),range(8)):
 setup(gx,gy,0,0,0,0,0,0,0,aim)
 old.call('AxeRect');new.call('CLAttackRect')
 a,b=(tuple(m.get(k) for k in ('RectX','RectY','RectW','RectH')) for m in (old,new))
 assert a==b
 stats['clipped_axes']+=1
# Actual rank prefix geometry: paired service output for valid prefix states,
# including empty ranks, all edge rectangles and random row spans.
rng=random.Random(7390704563);cat=json.loads((E/'B/fullgame/catalog.json').read_text())
for n in range(30000):
 old.m[128:256]=bytes(128)
 for slot in (0,1):
  p=rng.randrange(8)+8*slot;length=rng.randrange(len(cat['paths'][p])+1)
  old.put('Owner',slot);old.put('Base',p*16,slot);old.put('Length',length,slot);old.call('SyncTip',bank=1)
 for k,v in [('RectX',rng.choice([0,3,4,95,96,103,104,255,rng.randrange(104)])),('RectY',rng.choice([0,7,8,41,42,88,99,100,255,rng.randrange(100)])),('RectW',rng.randrange(16)),('RectH',rng.randrange(16)),('HitOwner',rng.randrange(2))]:old.put(k,v)
 new.m[128:256]=old.m[128:256]
 a=old.call('ToRect');b=new.call('ToRect')
 assert a[0]==b[0] and old.get('HitOwner')==new.get('HitOwner')
 # original caller-visible scratch outputs and persistent state preserved.
 assert bytes(old.m[128:245])==bytes(new.m[128:245]),(n,[(hex(i),old.m[i],new.m[i]) for i in range(128,245) if old.m[i]!=new.m[i]])
 stats['rect_pairs']+=1;maxima['v2_rect']=max(maxima['v2_rect'],a[2]);maxima['v3_rect']=max(maxima['v3_rect'],b[2])
# Direct door prefilter proof across entire legal player field, all door bits.
for x,y,d in itertools.product(range(97),range(89),range(4)):
 old.m[128:256]=bytes(128)
 for k,v in [('GirlX',x),('GirlY',y),('DoorOpen',d&1),('DoorTimer',rng.randrange(256))]:old.put(k,v)
 old.put('DoorOpen',d>>1,1);old.put('DoorTimer',rng.randrange(256),1);old.put('HP',rng.randrange(2),0);old.put('HP',rng.randrange(2),1)
 new.m[128:256]=old.m[128:256]
 old.call('DoorTouch');new.call('CLDoorFast');assert bytes(old.m[128:245])==bytes(new.m[128:245]),(x,y,d)
 stats['door_pairs']+=1
result={'counts':dict(stats),'cycles_including_jsr':dict(maxima),'mismatches':0}
(E/'proof-results.json').write_text(json.dumps(result,indent=2));print('PROOF',json.dumps(result),flush=True)
