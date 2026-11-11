from pathlib import Path
import re,json,sys
from py65.devices.mpu6502 import MPU
b=Path(sys.argv[1]);rom=(b/'bank2.bin').read_bytes();assert len(rom)==4096
a={m[1]:int(m[2],16) for l in (b/'bank2.sym').read_text().splitlines() if(m:=re.match(r'^(\w+)\s+([0-9a-f]{4})',l))}
results=[]
for vine in (0,1):
 m=MPU();m.memory[0xf000:0x10000]=rom;m.sp=255
 def put(n,v,i=0):m.memory[a[n]+i]=v
 rows=range(5) if vine==0 else range(9,4,-1)
 path=[(8,r) for r in rows]+[(c,4 if vine==0 else 5) for c in range(7,-1,-1)]
 def bit(c,r):return a['VineMap']+r*3+(0 if c<8 else 1 if c<12 else 2),1<<c if c<8 else 1<<(c-4) if c<12 else 128>>(c-12)
 for c,r in path:
  p,mask=bit(c,r);m.memory[p]|=mask
 put('TipRow',255,1-vine);put('CutCell',255,1-vine)
 put('TipCol',path[-1][0],vine);put('TipRow',path[-1][1],vine);put('CutCell',path[0][0]+16*path[0][1],vine)
 put('GrowTimer',180);put('GrowTimer',180,1);put('PlayerX',76);put('PlayerY',46 if vine==0 else 120);put('Rand',180)
 m.memory[0x284]=255;m.pc=a['VineLogic'];minsp=255
 for n in range(100000):
  if m.pc==a['ToB0Vines']:break
  m.step();minsp=min(minsp,m.sp)
 else:raise AssertionError('no bank return')
 routinecycles=m.processorCycles
 before=m.memory[a['GirlBlock']]
 # Probe the post-cut map with the same actual DirStrip code.
 expected=0
 for d,mask in enumerate((8,4,2,1)):
  put('V0',m.memory[a['PlayerX']]);put('V1',m.memory[a['PlayerY']]);m.a=d;m.x=0;m.sp=255;m.stPushWord(0x1ff);m.pc=a['DirStrip']
  for _ in range(1000):
   m.step()
   if m.pc==0x200:break
  if m.a:expected|=mask
 results.append({'vine':vine,'path':path,'VineLogic_cycles_before_return':routinecycles,'total_cycles_including_four_postcut_probes':m.processorCycles,'GirlBlock_stored':before,'GirlBlock_postcut_expected':expected,'minimum_stack_pointer':minsp,'remaining_map':m.memory[a['VineMap']:a['VineMap']+30]})
print(json.dumps(results,indent=2))
