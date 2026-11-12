#!/usr/bin/env python3
"""Actual assembled diagnostic ROM routines, RIOT-mirrored stack, host oracle."""
from pathlib import Path
import json,re,hashlib
from py65.devices.mpu6502 import MPU
ROOT=Path(__file__).resolve().parents[1]
SYM={m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-f]+)',(ROOT/'build/bank2.sym').read_text(),re.M)}
FIX=json.loads((ROOT/'tools/fixtures.json').read_text())
TOP=[46,54,62,70,78,106,114,122,130,138]
CB=[0]*8+[1]*4+[2]*2;CM=[1<<i for i in range(8)]+[16,32,64,128,128,64]
class Memory:
 def __init__(self):
  self.raw=[0]*65536;self.raw[0xf000:]=list((ROOT/'build/bank2.bin').read_bytes());self.writes=[]
 def __getitem__(self,a):
  if isinstance(a,slice):return [self[i] for i in range(*a.indices(65536))]
  if 0x100<=a<0x200:a &=255
  return self.raw[a]
 def __setitem__(self,a,v):
  if 0x80<=a<0x100:assert a<0xec,('data entered stack reserve',hex(a))
  if 0x100<=a<0x200:
   a &=255
   assert a>=0xec,('stack entered data',hex(a))
  assert 0x80<=a<0x100,hex(a)
  self.raw[a]=v&255;self.writes.append(a)
class Run:
 def __init__(self,fixture):
  self.mem=Memory();self.cpu=MPU(memory=self.mem);self.fixture=fixture;self.depth=0
  self.set('FixtureIndex',fixture);self.set('PlayerX',76);self.set('PlayerY',90)
  self.set('DiagCommand',1);self.call('DiagnosticTransaction')
 def set(self,k,v,i=0):self.mem[SYM[k]+i]=v
 def get(self,k,i=0):return self.mem[SYM[k]+i]
 def call(self,name):
  c=self.cpu;c.sp=0xff;c.stPushWord(0x01ff);c.pc=SYM[name];start=c.processorCycles;low=c.sp;steps=0
  while c.pc!=0x200:
   op=self.mem[c.pc];assert op!=0,(name,hex(c.pc));c.step();low=min(low,c.sp);steps+=1;assert steps<1000000
  self.depth=max(self.depth,255-low);return c.processorCycles-start
 def bitmap(self):return list(self.mem.raw[SYM['VineMap']:SYM['VineMap']+30])
 def paths(self):return [[tuple(q) for q in p[:self.get('Length',o)]] for o,p in enumerate(FIX['paths'][self.fixture])]
def bitmap(paths):
 out=[0]*30
 for p in paths:
  for x,y in p:out[3*y+CB[x]]|=CM[x]
 return out
def strip(x,y,d,paths):
 # Direct geometric AABB against historical 4x8 cells, no table reuse.
 rect=[(x+8,y,x+9,y+12),(x-1,y,x,y+12),(x,y+12,x+8,y+13),(x,y-1,x+8,y)][d]
 for p in paths:
  for c,r in p:
   l,t=48+4*c,TOP[r]
   if rect[0]<l+4 and l<rect[2] and rect[1]<t+8 and t<rect[3]:return 1
 return 0
def check(r,paths):
 assert r.bitmap()==bitmap(paths),(r.fixture,'bitmap')
 for o,p in enumerate(paths):
  assert r.get('Length',o)==len(p)
  assert r.get('TipRow',o)==(p[-1][1] if p else 255)
  if p:assert r.get('TipCol',o)==p[-1][0]
 x,y=r.get('PlayerX'),r.get('PlayerY');expected=sum(strip(x,y,d,paths)*b for d,b in enumerate([8,4,2,1]));assert r.get('GirlBlock')==expected,(r.fixture,'girl',r.get('GirlBlock'),expected)
 for o in range(2):assert r.get('MonsterBlock',o)==strip(r.get('MonsterX',o),r.get('MonsterY',o),r.get('ChaseDir',o),paths)
rows=[];maxdepth=0
for f in range(5):
 original=[[tuple(q) for q in p[:FIX['initial_lengths'][f][o]]] for o,p in enumerate(FIX['paths'][f])]
 for owner,path in enumerate(original):
  for cut,cell in enumerate(path):
   r=Run(f);check(r,original);r.set('PlayerX',48+cell[0]*4);r.set('PlayerY',TOP[cell[1]])
   r.set('DiagCommand',2);cycles=r.call('DiagnosticTransaction');expected=[list(p) for p in original];expected[owner]=path[:cut];check(r,expected)
   assert r.get('GrowTimer',owner)==150
   assert r.get('GrowTimer',1-owner)==179
   rows.append({'fixture':f,'owner':owner,'cut_index':cut,'length_before':len(path),'removed':len(path)-cut,'cycles_transaction':cycles,'stack_bytes_including_caller':r.depth,'after_paths':expected,'bitmap_after':r.bitmap(),'girl_block_after':r.get('GirlBlock'),'monster_block_after':[r.get('MonsterBlock',o) for o in range(2)]});maxdepth=max(maxdepth,r.depth)
# Miss preserves both vines; every cut above followed by exact prefix replay.
for f in range(5):
 r=Run(f);paths=r.paths();r.set('PlayerX',28);r.set('PlayerY',90);r.set('DiagCommand',2);cy=r.call('DiagnosticTransaction');check(r,paths);rows.append({'fixture':f,'miss_cycles':cy})
# Sequential cuts, independent countdown, empty/root reappearance, complete replay.
sequences=[]
for f in [0,1,2,4]:
 r=Run(f)
 for owner in [0,1]:
  p=r.paths()[owner];cell=p[0];r.set('PlayerX',48+4*cell[0]);r.set('PlayerY',TOP[cell[1]]);r.set('DiagCommand',2);r.call('DiagnosticTransaction');check(r,r.paths())
  assert r.get('Length',owner)==0
 after_two=[r.get('GrowTimer',o) for o in range(2)];events=[]
 for update in range(1,7200):
  before=[r.get('Length',o) for o in range(2)];cy=r.call('DiagnosticTransaction');after=[r.get('Length',o) for o in range(2)]
  if before!=after:events.append({'update':update,'lengths':after,'cycles':cy});check(r,r.paths())
  if all(after[o]==len(FIX['paths'][f][o]) for o in range(2)):break
 else:raise AssertionError('replay horizon insufficient')
 sequences.append({'fixture':f,'grace_after_two_cuts':after_two,'events':events,'final_update':update});maxdepth=max(maxdepth,r.depth)
result={'rom_sha256':hashlib.sha256((ROOT/'build/TheCabin_NTSC_F6.bin').read_bytes()).hexdigest(),'scope':'Actual bank2 assembler, mirrored stack; py65 has no TIA/timer model. Fixtures injected by ROM loader; no game-reachability claim.','all_cases_passed':True,'cut_cases':sum('cut_index' in x for x in rows),'max_transaction_cycles':max(x.get('cycles_transaction',0) for x in rows),'max_observed_stack_bytes_including_outer_caller':maxdepth,'stack_reserved_bytes':20,'cases':rows,'sequences':sequences}
(ROOT/'evidence/cpu-results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['cases','sequences']},indent=2))
