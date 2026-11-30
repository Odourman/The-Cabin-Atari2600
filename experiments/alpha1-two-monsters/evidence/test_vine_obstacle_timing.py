"""Long whole-ROM CPU/RIOT timing model, with both vine tips forced against obstacles.
A 262-line model PASS is NOT a Stella/TIA renderer or independent gameplay PASS.
"""
import collections
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'evidence'))
import frame_timing as ft

A=ft.syms
def blocked_both(m):
    for vine,row,blocked,origin in ((0,1,2,0),(1,8,7,9)):
        for rr in (row,blocked,origin):
            addr=A['VineMap']+rr*3+1
            m.ram[addr&0x7f] |= 16
        m.ram[(A['TipCol']+vine)&0x7f]=8
        m.ram[(A['TipRow']+vine)&0x7f]=row
        m.ram[(A['VineDir']+vine)&0x7f]=2 if vine==0 else 3
        m.ram[(A['VineRun']+vine)&0x7f]=1
        m.ram[(A['GrowTimer']+vine)&0x7f]=1
    m.ram[A['Rand']&0x7f]=0x5a
for count in (550,1200):
    results=ft.run(blocked_both,frames=count)
    assert len(results)==count
    assert all(x==262 for x in results),(count,collections.Counter(results))
    print(f'BLOCKED_VINES_MODEL={count} frames; scanlines={dict(collections.Counter(results))}; PASS (synthetic only)')
