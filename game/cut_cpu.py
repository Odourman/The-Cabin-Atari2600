"""Actual candidate bank2 machine-code suffix tests. No TIA or gameplay claim."""
from pathlib import Path
import re,random,json,hashlib
from py65.devices.mpu6502 import MPU
root=Path(__file__).resolve().parent
syms={m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(root/'build/bank2.sym').read_text(),re.M)}
rom=(root/'build/bank2.bin').read_bytes()
D=((1,0),(-1,0),(0,1),(0,-1))
def bits(paths):
    result=[0]*30
    for p in paths:
        for col,row in p:
            i,m=(0,1<<col) if col<8 else (1,1<<(col-4)) if col<12 else (2,128>>(col-12))
            result[row*3+i]|=m
    return result
def direction(p,i):
    if len(p)<2:return 2+i
    return D.index((p[-1][0]-p[-2][0],p[-1][1]-p[-2][1]))
rng=random.Random(20261130)
stats={'cases':0,'max_cycles':0,'max_cells':0,'within_1984':0}
def case(paths,owner,cutidx):
    m=[0]*65536;m[0xf000:]=rom
    def write(name,value,index=0):m[syms[name]+index]=value
    for i,v in enumerate(bits(paths)):write('VineMap',v,i)
    for i,p in enumerate(paths):
        write('TipRow',p[-1][1] if p else 255,i);write('TipCol',p[-1][0] if p else 0,i)
        write('VineDir',direction(p,i),i);write('CutCell',255,i)
    target=paths[owner][cutidx];write('CutCell',target[1]*16+target[0],owner);write('Rand',87)
    m[0x200:0x204]=[0x20,syms['RetractStep']&255,syms['RetractStep']>>8,0]
    cpu=MPU(memory=m,pc=0x200);cpu.x=owner;cpu.sp=255
    while cpu.pc!=0x203:
        cpu.step()
        assert cpu.processorCycles<30000
    assert cpu.sp==255 and cpu.x==owner
    expected=[p[:] for p in paths];expected[owner]=expected[owner][:cutidx]
    assert m[syms['VineMap']:syms['VineMap']+30]==bits(expected),(paths,owner,cutidx)
    assert m[syms['CutCell']+owner]==255
    for i,p in enumerate(expected):
        assert m[syms['TipRow']+i]==(p[-1][1] if p else 255)
        if p:assert m[syms['TipCol']+i]==p[-1][0]
    if expected[owner]:
        assert m[syms['VineRun']+owner]&64 and m[syms['VineDir']+owner]==direction(expected[owner],owner)
    assert 120<=m[syms['GrowTimer']+owner]<=151
    stats['cases']+=1;stats['max_cycles']=max(stats['max_cycles'],cpu.processorCycles)
    stats['max_cells']=max(stats['max_cells'],sum(map(len,paths)));stats['within_1984']+=cpu.processorCycles<=1984
for trial in range(500):
    paths=[[(8,0)],[(8,9)]]
    for i,p in enumerate(paths):
        for _ in range(45):
            dirs=list(D);rng.shuffle(dirs)
            for dx,dy in dirs:
                x,y=p[-1][0]+dx,p[-1][1]+dy
                if not 0<=x<14 or not i*5<=y<i*5+5 or (x,y) in p:continue
                if sum(abs(x-a)+abs(y-b)==1 for a,b in p)!=1:continue
                p.append((x,y));break
            else:break
    for i,p in enumerate(paths):
        for j in range(len(p)):case(paths,i,j)
print(json.dumps(stats,indent=2));(root/'build/cut-cpu.json').write_text(json.dumps(stats,indent=2)+'\n')
