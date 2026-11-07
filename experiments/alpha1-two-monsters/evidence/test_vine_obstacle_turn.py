#!/usr/bin/env python3
"""Scoped actual 6502 regression: blocked vine tip tests both 90-degree exits.

Run against built ROM's bank2.bin and bank2.sym. No TIA rendering is emulated.
"""
from pathlib import Path
import argparse
import json
import re
from py65.devices.mpu6502 import MPU

HERE=Path(__file__).resolve().parents[1]

def labels(path):
    d={}
    for l in path.read_text().splitlines():
        m=re.match(r'^(\w+)\s+([0-9a-fA-F]{4})',l)
        if m:d[m[1]]=int(m[2],16)
    return d

def scenario(vine,case,binfile,symfile):
    t=labels(symfile)
    c=MPU()
    c.memory[0xf000:0x10000]=binfile.read_bytes()
    row=1 if vine==0 else 8
    path_dir=2 if vine==0 else 3
    def cell(r,x):
        a=t['VineMap']+3*r+(0 if x<8 else 1 if x<12 else 2)
        mask=(1<<x if x<8 else 1<<(x-8+4) if x<12 else 0x80>>(x-12))
        c.memory[a]|=mask
    for r in (row,0 if vine==0 else 9,2 if vine==0 else 7):
        cell(r,8)
    if case=='both_perpendicular_blocked':
        cell(row,7);cell(row,9)
    if case=='first_perpendicular_blocked_by_monster':
        c.memory[t['HP']]=1
        c.memory[t['MonsterX']]=84
        c.memory[t['MonsterY']]=54 if vine==0 else 130
    c.memory[t['Rand']]=0x5a
    for key,val in [('TipRow',row),('TipCol',8),('VineDir',path_dir),('VineRun',1)]:
        c.memory[t[key]+vine]=val
    result=[]
    for n in range(3):
        c.sp=255
        c.stPushWord(0x1ff)
        c.pc=t['TryGrow']
        c.x=vine
        ticks=c.processorCycles
        for i in range(12000):
            c.step()
            if c.pc==0x200:break
        else:raise AssertionError('TryGrow did not return')
        result.append({'attempt':n+1,'col':c.memory[t['TipCol']+vine],
                       'row':c.memory[t['TipRow']+vine],
                       'direction':c.memory[t['VineDir']+vine],
                       'run':c.memory[t['VineRun']+vine],
                       'cycles':c.processorCycles-ticks})
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--binary',default=str(HERE/'build'/'bank2.bin'))
    parser.add_argument('--symbols',default=str(HERE/'build'/'bank2.sym'))
    parser.add_argument('--expected',choices=['fixed','baseline'],default='fixed')
    args=parser.parse_args()
    out={}
    for vine in range(2):
        for case in ('blocked_forward','both_perpendicular_blocked','first_perpendicular_blocked_by_monster'):
            a=scenario(vine,case,Path(args.binary),Path(args.symbols))
            out[f'vine{vine}_{case}']=a
            if args.expected=='baseline':
                assert a[0]['col']==a[1]['col']==a[2]['col']==8, (vine,case,a)
                continue
            assert a[0]['col']==8 and a[0]['run']==128,(vine,case,a)
            if case=='blocked_forward':
                assert a[1]['col']==9 and a[1]['direction']==0 and a[1]['run']==1,(vine,case,a)
            elif case=='both_perpendicular_blocked':
                assert a[1]['col']==8 and a[1]['run']==129,(vine,case,a)
                assert a[2]['col']==8 and a[2]['run']==2,(vine,case,a)
            else:
                assert a[1]['col']==8 and a[1]['run']==129,(vine,case,a)
                assert a[2]['col']==7 and a[2]['direction']==1 and a[2]['run']==1,(vine,case,a)
    print(json.dumps({'result':'PASS','expected':args.expected,'scenarios':out,
      'limit':'actual bank2 CPU instructions only, not a real Stella/TIA playtest'},indent=2))
if __name__=='__main__':
    main()
