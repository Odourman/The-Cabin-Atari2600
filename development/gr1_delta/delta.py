#!/usr/bin/env python3
"""Narrow G5 phase-split equivalence against actual G3 machine code and
independent rank-cell rectangle oracle. Not a new stress campaign."""
from pathlib import Path
import sys,json,random,itertools,collections
R=Path(__file__).resolve().parents[2];G3=Path(sys.argv[1]).resolve();G5=Path(sys.argv[2]).resolve();F=Path(sys.argv[3]).resolve()
src=(R/'development/r5/z7_phase.py').read_text().split('for mode in (0,64,128,192):')[0]
def env(path):
 ns={'__file__':str(R/'development/r5/z7_phase.py')}
 exec(src.replace("root=Path(__file__).resolve().parents[2]/'fullgame'","root=Path("+repr(str(path))+")"),ns)
 return ns
a,b=env(G3),env(G5);P=b['paths'];S=b['S'][3]
# Test-only corrected unsplit G3 reference: isolate flag from MonsterDrag+1.
# Exactly three zero-page operands, no other byte changes; archived G3 untouched.
ref=bytearray(a['rom'][3]);sy=a['S'][3]
for start,end,op in [('MoveGirl','MonsterStep',0x85),('Contact','CLContactDone',0xa5),('GRSweep',None,0xe6)]:
 lo=sy[start]-0xf000;hi=sy[end]-0xf000 if end else 0xf70
 sites=[i for i in range(lo,hi-1) if ref[i:i+2]==bytes((op,0x92))]
 assert len(sites)==1,(start,sites)
 ref[sites[0]+1]=0xb8
a['rom'][3]=bytes(ref)
class B3(a['Mem']):
 def __getitem__(self,x):
  if x==12:return self.fire
  return super().__getitem__(x)
 def __setitem__(self,x,y):
  if x==12:return
  return super().__setitem__(x,y)
class B5(b['Mem']):
 def __getitem__(self,x):
  if x==12:return self.fire
  return super().__getitem__(x)
 def __setitem__(self,x,y):
  if x==12:return
  return super().__setitem__(x,y)
def make(cls,mode=0):
 m=cls();m.fire=128;m.m[0x282]=191|mode;m.phase('Game',3,'WaitOver',3);return m
C=collections.Counter();rng=random.Random(7414538)
for i,j in itertools.product(range(8),range(8,16)):
 for l0,l1 in itertools.product((0,1,len(P[i])//2,len(P[i])),(0,1,len(P[j])//2,len(P[j]))):
  m=make(B5);b['setvine'](m,0,i,l0);b['setvine'](m,1,j,l1)
  for k in range(8):
   x,y=rng.randrange(104),rng.randrange(100);w,h=rng.choice((1,8,9,10)),rng.choice((1,8,12,16,18))
   for n,v in [('RectX',x),('RectY',y),('RectW',w-1),('RectH',h-1)]:m.set(n,v)
   matches=[(r,o) for o,(path,length) in enumerate(((P[i],l0),(P[j],l1))) for c,r in path[:length] if x<c*4+4 and x+w>c*4 and y<r*8+8 and y+h>r*8]
   cpu=m.call('ToRect',bank=3)
   assert bool(cpu.p&1)==bool(matches),(i,j,l0,l1,x,y,w,h)
   if matches:
    row=min(r for r,o in matches)
    assert m.get('HitOwner')==max(o for r,o in matches if r==row)
   C['rectangle_cases']+=1
# Compare logical state, not scratch or pending flag. G3 transaction commits
# in OS; G5 commits the identical operations before selecting next image.
persist=[x for x in list(range(0x80,0x9b))+[0xa0,0xa1]+list(range(0xc0,0xe0))+[0xee,0xef]+list(range(0xf0,0xf5))]
def check(raw,joy,sw,fire):
 m,n=B3(),B5()
 for q in (m,n):
  q.m[128:245]=raw;q.m[0xb8]=0;q.m[0x280]=joy;q.m[0x282]=sw;q.fire=fire
 m.phase('Game',3,'WaitOver',3);n.phase('Game',3,'WaitOver',3)
 n.phase('SelectRender',3,'GRNoPending',3)
 bad=[(hex(x),m.m[x],n.m[x]) for x in persist if m.m[x]!=n.m[x]]
 if m.get('SkipGrow'):assert m.get('HitOwner')==n.get('HitOwner')
 if bad:
  print('MISMATCH',raw.hex(),joy,sw,fire,bad,flush=True)
  def trace(cls,ns,label):
   from py65.devices.mpu6502 import MPU
   q=cls();q.m[128:245]=raw;q.m[0x280]=joy;q.m[0x282]=sw;q.fire=fire
   sy=ns['S'];watch={sy[3][k]:k for k in ('MoveGirl','MonsterStep','CLDoorFast','Contact','GRLethal','CLContactDone','FireSampled','Attack','WaitOver')}
   if label=='G5':watch.update({sy[3][k]:k for k in ('SelectRender','GRNoPending')})
   q.bank=3;c=MPU(memory=q,pc=sy[3]['Game']);c.sp=255
   def step(end):
    while not(q.bank==3 and c.pc==sy[3][end]):
     if q.bank==3 and c.pc in watch:
      print(label,watch[c.pc],c.processorCycles,c.a,c.x,c.y,c.p,[(k,q.get(k)) for k in ('GirlX','GirlY','HP','MonsterX','MonsterY','Tick','Walk','Facing','Edges','Input','Dead')],q.get('HP',1),q.get('MonsterX',1),q.get('MonsterY',1),flush=True)
     c.step();assert c.processorCycles<15000
   step('WaitOver')
   print(label,'OS end',[(k,q.get(k)) for k in ('GirlX','GirlY','HP','MonsterX','MonsterY','Tick','Walk','Facing','Edges','Input','Dead')],q.get('HP',1),q.get('MonsterX',1),q.get('MonsterY',1),flush=True)
   if label=='G5':
    q.bank=3;c=MPU(memory=q,pc=sy[3]['SelectRender']);c.sp=255
    step('GRNoPending')
  trace(B3,a,'G3');trace(B5,b,'G5')
  raise AssertionError(bad)
 assert m.m[0x15:0x1b]==n.m[0x15:0x1b]
 C['transaction_cases']+=1
raw=(F/'timing.bin').read_bytes()
for i in range(0,len(raw),117):check(raw[i:i+117],255,255,0)
for i,j,aim,fire in itertools.product(range(8),range(8,16),range(8),(0,128)):
 m=make(B5,64);b['setvine'](m,0,i,len(P[i]));b['setvine'](m,1,j,len(P[j]))
 for k,v in [('GirlX',48),('GirlY',42),('Tick',(aim*8-1)&255),('Aim',aim),('SwingAim',aim),('MinBin',99),('SecBin',59),('FrameCnt',59),('XFrac',255),('YFrac',255)]:m.set(k,v)
 for o in (0,1):
  for k,v in [('HP',5),('MonsterX',50+o*8),('MonsterY',36+o*4),('Speed',249),('SpeedAcc',255),('DoorOpen',1),('DoorTimer',1),('Timer',1),('ChaseDir',o)]:m.set(k,v,o)
 check(bytes(m.m[128:245]),([7,11,13,14,5,6,9,10][aim]<<4)|15,255,fire)
print('GR_DELTA',json.dumps(dict(C)),flush=True)
Path('evidence/delta.json').write_text(json.dumps(dict(C),indent=2))
