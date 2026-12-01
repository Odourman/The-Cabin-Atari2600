#!/usr/bin/env python3
"""Developer property regression for vine retreat (real bank2 6502 instructions).
255 nonzero RNG seeds x 2 vines, 90 growth attempts each; test four cut points.
A PASS is bounded CPU evidence, not independent gameplay verification.
"""
from pathlib import Path
from py65.devices.mpu6502 import MPU
import json
import re

ROOT=Path(__file__).resolve().parents[1]
rom=(ROOT/'build'/'bank2.bin').read_bytes()
symbols={}
for l in (ROOT/'build'/'bank2.sym').read_text().splitlines():
    m=re.match(r'^(\w+)\s+([0-9a-fA-F]{4})',l)
    if m:symbols[m[1]]=int(m[2],16)
A=symbols
CELL_BITS=[(0,1<<i) for i in range(8)] \
    +[(1,1<<(i-8+4)) for i in range(8,12)] \
    +[(2,128>>(i-12)) for i in range(12,14)]

def cells(memory):
    return {(r,x) for r in range(10) for x,(off,mask) in enumerate(CELL_BITS)
            if memory[A['VineMap']+r*3+off]&mask}

def call(cpu,at,vine):
    cpu.sp=255
    cpu.stPushWord(0x1ff)
    cpu.pc=at
    cpu.x=vine
    for _ in range(10000):
        cpu.step()
        if cpu.pc==0x200:return
    raise RuntimeError('Routine did not return')

n_paths=0
n_cuts=0
issues=[]
sizes=[]
for vine in range(2):
    for seed in range(1,256):
        c=MPU()
        c.memory[0xf000:0x10000]=rom
        c.memory[A['Rand']]=seed
        c.memory[A['TipRow']+vine]=255
        c.memory[A['CutCell']+vine]=255
        trajectory=[]
        last=set()
        for frame in range(90):
            call(c,A['TryGrow'],vine)
            now=cells(c.memory)
            if len(now)>len(last):
                pos=(c.memory[A['TipRow']+vine],c.memory[A['TipCol']+vine])
                trajectory.append(pos)
                if now!=set(trajectory):
                    issues.append(('growth_graph',vine,seed,frame))
            last=now
        n_paths+=1
        sizes.append(len(trajectory))
        if len(trajectory)<2:
            continue
        snapshot=c.memory[:]
        cut_points=set((0,1,len(trajectory)//2,len(trajectory)-1))
        for index in sorted(cut_points):
            cpu=MPU(memory=snapshot[:])
            r,x=trajectory[index]
            cpu.memory[A['CutCell']+vine]=(r<<4)|x
            for _ in range(len(trajectory)+3):
                if cpu.memory[A['CutCell']+vine]==255:break
                call(cpu,A['RetractStep'],vine)
            n_cuts+=1
            actual=cells(cpu.memory)
            expected=set(trajectory[:index])
            tip=(cpu.memory[A['TipRow']+vine],cpu.memory[A['TipCol']+vine])
            expected_tip=trajectory[index-1] if index else (255,x)
            if (actual!=expected or cpu.memory[A['CutCell']+vine]!=255
                or tip[0]!=expected_tip[0] or (index and tip!=expected_tip)):
                issues.append(('retraction',vine,seed,index,
                               len(actual^expected),tip,expected_tip))
assert not issues,issues[:5]
print(json.dumps({'status':'PASS','paths':n_paths,'cut_retractions':n_cuts,
    'minimum_cells':min(sizes),'maximum_cells':max(sizes),
    'mean_cells':round(sum(sizes)/len(sizes),2),
    'scope':'actual 6502 bank2 instructions in py65; bounded path search, not Stella or completeness proof'}))
