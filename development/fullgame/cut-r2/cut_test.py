"""R2: generate ROM tables, native DASM build and py65 execution tests.
Geometry is provisional T1B hybrid4x8 H12/V16, no gameplay ROM or TIA claim.
"""
import collections, json, random, re, sys, hashlib, subprocess
from pathlib import Path
D=((1,0),(-1,0),(0,1),(0,-1))
T=[46,54,62,70,78,86,94,102,106,114,122,130,138]
E=T[1:]+[146]
ROOT=((13,0),(13,12))
def rect(p):
 x,y=p;return (28+4*x,T[y],32+4*x,E[y])
def allowed(p,v):
 x,y=p
 if not(0<=x<26 and 0<=y<13):return False
 l,t,r,b=rect(p)
 return 40<=l and r<=120 and ((x==13 and (t<62 if v==0 else b>130)) or (t>=62 and b<=130))
CELLS=[(x,y) for y in range(13) for x in range(26) if any(allowed((x,y),v) for v in range(2))]
IDS={p:i for i,p in enumerate(CELLS)}
# 4x2 tiles over rows 2..9; last normal row and four root cells pack into 3 bytes.
ORDER=[(x,y) for row in range(2,10,2) for col in range(3,23,4) for y in range(row,row+2) for x in range(col,col+4)]
ORDER += [(x,10) for x in range(3,23)] + [(13,y) for y in (0,1,11,12)]
assert len(CELLS)==len(ORDER)==184 and set(CELLS)==set(ORDER)
BIT={p:i for i,p in enumerate(ORDER)}
def generate():
 tables={"ByteIndex":[BIT[p]//8 for p in CELLS],"CellMask":[1<<(BIT[p]%8) for p in CELLS],"ClearMask":[255^(1<<(BIT[p]%8)) for p in CELLS],"CellCol":[p[0] for p in CELLS],"CellRow":[p[1] for p in CELLS]}
 for name,(dx,dy) in zip(("Right","Left","Down","Up"),D):
  if name in ("Down","Up"):tables["Prev"+name]=[IDS.get((x-dx,y-dy),255) for x,y in CELLS]
  masks=[]; nxt=[]
  for p in CELLS:
   q=p;mask=0
   while q in BIT and BIT[q]//8==BIT[p]//8:
    mask|=1<<(BIT[q]%8)
    q=(q[0]-dx,q[1]-dy)
   masks.append(255^mask);nxt.append(IDS.get(q,255))
  tables["ChunkMask"+name]=masks;tables["Next"+name]=nxt
 out=[]
 for name,values in tables.items():
  out+=[name]
  for i in range(0,len(values),16):out+=["        byte "+",".join("$%02x"%v for v in values[i:i+16])]
 Path("tables.inc").write_text("\n".join(out)+"\n")
def legal(paths,v,p,d):
 if not allowed(p,v):return False
 l,t,r,b=rect(p);a=((l,t-16,r+12,b+16),(l-12,t-16,r,b+16),(l-12,t,r+12,b+16),(l-12,t-16,r+12,b))[d]
 return not any(a[0]<q[2] and q[0]<a[2] and a[1]<q[3] and q[1]<a[3] for q in (rect(c) for path in paths for c in path))
def runs(path):
 out=[];last=None
 for a,b in zip(path,path[1:]):
  direction=D.index((b[0]-a[0],b[1]-a[1]))
  if direction==last:out[-1]=IDS[b]
  else:out.append(IDS[b])
  last=direction
 return out
def bitmap(paths):
 bits=0
 for path in paths:
  for p in path:bits|=1<<BIT[p]
 return bits.to_bytes(23,"little")
def encode(paths):
 r=[runs(p) for p in paths]
 assert sum(map(len,r))<=32,"test allocation exceeded (not a gameplay cap)"
 pool=r[0]+[0]*(32-len(r[0])-len(r[1]))+r[1][::-1]
 return bitmap(paths),pool,[IDS[p[-1]] if p else 255 for p in paths],list(map(len,r))
class Memory:
 def __init__(self,code):
  self.m=bytearray(65536); self.m[0xf000:0xf000+len(code)]=code; self.low=255
 def __getitem__(self,a):return self.m[a-256 if 0x180<=a<=0x1ff else a]
 def __setitem__(self,a,v):
  if 0x180<=a<=0x1ff:
   self.low=min(self.low,a-256);assert a>=0x1f0; a-=256
  else:assert 0x80<=a<=0xc8,(hex(a),v)
  self.m[a]=v
def test():
 from py65.devices.mpu6502 import MPU
 code=Path("cut.bin").read_bytes()
 symbols={m[1]:int(m[2],16) for m in re.finditer(r"^(\w+)\s+([0-9a-fA-F]+)",Path("cut.sym").read_text(),re.M)}
 assert symbols["Entry"]==0xf000
 stats=collections.Counter();maximum=None;bins=collections.Counter();rng=random.Random(20261130)
 def case(paths,target):
  nonlocal maximum
  m=Memory(code);bm,pool,tips,counts=encode(paths)
  m.m[0x80:0x97]=bm;m.m[0x97:0xb7]=bytes(pool);m.m[0xb7:0xb9]=bytes(tips);m.m[0xb9:0xbb]=bytes(counts)
  m.m[0xbb]=IDS.get(target,255)
  cpu=MPU(memory=m,pc=symbols["Entry"]);cpu.sp=255
  while cpu.pc!=symbols["Stop"]:
   cpu.step()
   assert cpu.processorCycles<50000
  assert cpu.sp==255
  owner=next((i for i,p in enumerate(paths) if target in p),None)
  oracle=[p[:] for p in paths]
  if owner is not None:oracle[owner]=oracle[owner][:oracle[owner].index(target)]
  ob,op,ot,oc=encode(oracle)
  assert m.m[0x80:0x97]==ob and list(m.m[0xb7:0xb9])==ot and list(m.m[0xb9:0xbb])==oc
  assert bool(cpu.p&1)==(owner is not None)
  if owner is not None:assert m.m[0xbc]==owner
  for i,p in enumerate(oracle):
   rr=runs(p)
   got=list(m.m[0x97:0x97+len(rr)]) if i==0 else [m.m[0xb6-k] for k in range(len(rr))]
   assert got==rr
  stats["cases"]+=1;stats["cuts"]+=owner is not None;stats["misses"]+=owner is None
  stats["within_1984"]+=cpu.processorCycles<=1984;stats["within_3520"]+=cpu.processorCycles<=3520
  stats["max_stack"]=max(stats["max_stack"],256-m.low)
  stats["max_cells"]=max(stats["max_cells"],sum(map(len,paths)));stats["max_runs"]=max(stats["max_runs"],sum(counts))
  bins[str((cpu.processorCycles//500)*500)]+=1
  if maximum is None or cpu.processorCycles>maximum["cycles"]:maximum={"cycles":cpu.processorCycles,"target":target,"paths":[p[:] for p in paths],"owner":owner}
 for seed in range(120):
  paths=[[],[]];ds=[2,3]
  for tick in range(240):
   v=rng.randrange(2);p=paths[v]
   if p and rng.random()<0.025:
    target=rng.choice(p);case(paths,target);paths[v]=p[:p.index(target)]
   else:
    choices=[ds[v]]*3+list(range(4));rng.shuffle(choices)
    if not p:choices=[2 if v==0 else 3]
    for d in choices:
     dx,dy=D[d];q=(p[-1][0]+dx,p[-1][1]+dy) if p else ROOT[v]
     if legal(paths,v,q,d):p.append(q);ds[v]=d;break
   if tick in (60,120,180,239):
    for target in [q for p in paths for q in p]:case(paths,target)
    case(paths,next(q for q in CELLS if all(q not in p for p in paths)))
 case([[],[]],(-1,-1))
 result={"scope":"actual assembled NMOS 6502 routine in py65; excludes axe geometry, actor collision cache, growth CPU, TIA, fullgame","rom_bytes":len(code),"sha256":hashlib.sha256(code).hexdigest(),"stats":dict(stats),"cycle_bins":dict(bins),"worst":maximum}
 print(json.dumps(result,indent=2))
 Path("results.json").write_text(json.dumps(result,indent=2)+"\n")
if __name__=="__main__":
 if sys.argv[1]=="generate":generate()
 elif sys.argv[1]=="test":test()
