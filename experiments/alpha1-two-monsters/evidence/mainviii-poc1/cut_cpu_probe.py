from pathlib import Path
import re,json,sys
from py65.devices.mpu6502 import MPU
folder=Path(sys.argv[1]);rom=(folder/'bank2.bin').read_bytes();assert len(rom)==4096; a={m[1]:int(m[2],16) for l in (folder/'bank2.sym').read_text().splitlines() if(m:=re.match(r'^(\w+)\s+([0-9a-f]{4})',l))}
def run(path,cut,vine):
 m=MPU();m.memory[0xf000:0x10000]=rom
 def put(n,v,i=0):m.memory[a[n]+i]=v
 def bit(c,r):return a['VineMap']+r*3+(0 if c<8 else 1 if c<12 else 2),(1<<c if c<8 else 1<<(c-4) if c<12 else 128>>(c-12))
 # Verify that each segment is accepted by the actual existing Clearance.
 for i,(c,r) in enumerate(path):
  if i:
   pc,pr=path[i-1];direction={(1,0):0,(-1,0):1,(0,1):2,(0,-1):3}[(c-pc,r-pr)]
   put('V0',c);put('V1',r);put('Temp',direction)
   m.x=vine;m.sp=255;m.stPushWord(0x1ff);m.pc=a['Clearance']
   for _ in range(10000):
    m.step()
    if m.pc==0x200:break
   assert m.a==0,('Clearance rejected',vine,i,c,r)
  idx,mask=bit(c,r);m.memory[idx]|=mask
 # The other vine has a root; this must remain unchanged.
 other=(8,9 if vine==0 else 0)
 idx,mask=bit(*other);m.memory[idx]|=mask
 put('TipCol',path[-1][0],vine);put('TipRow',path[-1][1],vine);put('CutCell',cut[1]*16+cut[0],vine);put('Rand',180)
 cycles=m.processorCycles;steps=0
 while m.memory[a['CutCell']+vine]!=255:
  m.x=vine;m.sp=255;m.stPushWord(0x1ff);m.pc=a['RetractStep']
  for _ in range(10000):
   m.step()
   if m.pc==0x200:break
  else:raise AssertionError('no RTS')
  steps+=1;assert steps<80
 remain={(c,r) for r in range(10) for c in range(14) if (lambda t:m.memory[t[0]]&t[1])(bit(c,r))}
 assert remain==set(path[:path.index(cut)])|{other},(remain,path,cut)
 return {'vine':vine,'path_cells':len(path),'suffix':len(path)-path.index(cut),'cycles':m.processorCycles-cycles,'calls':steps,'prefix_correct':True,'other_vine_preserved':True,'actual_clearance_accepts_path':True}
results=[]
for vine in (0,1):
 rows=range(5) if vine==0 else range(9,4,-1)
 path=[(8,r) for r in rows]+[(c,4 if vine==0 else 5) for c in range(7,-1,-1)]
 for cut in (path[0],path[len(path)//2],path[-1]):results.append(run(path,cut,vine))
print(json.dumps(results,indent=2))
