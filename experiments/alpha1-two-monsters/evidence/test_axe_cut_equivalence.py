#!/usr/bin/env python3
"""Exact 6502 AxeCutCheck equivalence: baseline vs optimized bank2.

Compare gameplay-observable results, including first cut cell, SwingHit, SFX,
across boundary pixels, both regions, six sample points, captured vine,
random maps and misses. No TIA renderer: developer CPU evidence only.
"""
import argparse
from pathlib import Path
import json,random,re
from py65.devices.mpu6502 import MPU

def labels(path):
    result={}
    for l in path.read_text().splitlines():
        m=re.match(r'^([A-Za-z_]\w*)\s+([0-9a-fA-F]{4})',l)
        if m:result[m[1]]=int(m[2],16)
    return result

def machine(directory):
    d=Path(directory)
    c=MPU()
    c.memory[0xf000:0x10000]=(d/'bank2.bin').read_bytes()
    return c,labels(d/'bank2.sym')

def put_cell(map_bytes,row,col):
    byte=0 if col<8 else 1 if col<12 else 2
    mask=(1<<col if col<8 else 1<<(col-8+4) if col<12 else 0x80>>(col-12))
    map_bytes[row*3+byte]|=mask

def run_one(bank,case):
    cpu,syms=bank
    mem=cpu.memory
    for addr in range(0x80,0x100):mem[addr]=0
    for addr in (0x15,0x17):mem[addr]=0
    for name,val in [('Swing',case['swing']),('SwingHit',case['hit']),
                     ('AxeX',case['x']),('AxeY',case['y']),
                     ('Captured',case['captured'])]:
        mem[syms[name]]=val
    mem[syms['CutCell']]=255;mem[syms['CutCell']+1]=255
    mem[syms['VineMap']:syms['VineMap']+30]=case['map']
    cpu.sp=0xff
    cpu.stPushWord(0x1ff)
    cpu.pc=syms['AxeCutCheck']
    at=cpu.processorCycles
    for n in range(7000):
        cpu.step()
        if cpu.pc==0x200:break
    else:raise RuntimeError(f"AxeCutCheck did not RTS in 7k steps; case={case}")
    return (tuple(mem[syms['CutCell']:syms['CutCell']+2]),
            mem[syms['SwingHit']],mem[syms['SndA']],mem[0x15],mem[0x17]),cpu.processorCycles-at

def scenarios():
    rnd=random.Random(26001108)
    # Focus tests on each of the six original sample locations.
    for row in range(10):
        for col in range(14):
            for offset in (0,4,7):
                for yoff in (0,7):
                    x=48+4*col-offset
                    y=([46,54,62,70,78,114,122,130,138,146][row])-yoff
                    if 20<=x<=132 and 30<=y<=146:
                        m=[0]*30
                        put_cell(m,row,col)
                        yield {'x':x,'y':y,'map':m,'swing':6,'hit':0,'captured':0}
                        for captured in (1,2):
                            yield {'x':x,'y':y,'map':m,'swing':6,'hit':0,'captured':captured}
    for j in range(4500):
        x=rnd.randrange(20,133);y=rnd.randrange(30,147)
        m=[0]*30
        for _ in range(rnd.randrange(0,16)):
            put_cell(m,rnd.randrange(10),rnd.randrange(14))
        yield {'x':x,'y':y,'map':m,
               'swing':rnd.randrange(0,7),'hit':rnd.randrange(0,4)==0,
               'captured':rnd.randrange(0,3)}

def check_masks(bank):
    _,syms=bank
    mem=bank[0].memory
    for index in range(64):
        x=40+index
        masks=[0,0,0]
        for dx in (0,4,7):
            px=x+dx
            if not 48<=px<104:continue
            col=(px-48)//4
            bb=0 if col<8 else 1 if col<12 else 2
            bit=1<<col if col<8 else 1<<(col-8+4) if col<12 else 0x80>>(col-12)
            masks[bb]|=bit
        for bb in range(3):
            assert mem[syms[f'AxePresence{bb}']+index]==masks[bb],(index,bb,masks)
    return True

ap=argparse.ArgumentParser()
ap.add_argument('--baseline-dir',required=True)
ap.add_argument('--candidate-dir',default='build')
opts=ap.parse_args()
base=machine(opts.baseline_dir)
new=machine(opts.candidate_dir)
check_masks(new)
worst_old=(0,None);worst_new=(0,None);diffs=[]
count=0;positives=0
for case in scenarios():
    a,cy_a=run_one(base,case)
    b,cy_b=run_one(new,case)
    if a!=b:raise AssertionError({'case':case,'baseline':a,'candidate':b})
    if a[1] and not case['hit']:positives+=1
    worst_old=max(worst_old,(cy_a,count))
    worst_new=max(worst_new,(cy_b,count))
    diffs.append(cy_a-cy_b);count+=1
print(json.dumps({'status':'PASS',
 'cases':count,'positive_cut_or_hit_cases':positives,
 'mask_table_entries_checked':192,
 'all_gameplay_observables_identical':True,
 'worst_cycles_baseline':worst_old[0],
 'worst_cycles_candidate':worst_new[0],
 'mean_cycles_saved':round(sum(diffs)/len(diffs),2),
 'minimum_cycles_saved':min(diffs),
 'maximum_cycles_saved':max(diffs),
 'scope':'actual bank2 py65 CPU instructions; not TIA or independent verification'},indent=2))
