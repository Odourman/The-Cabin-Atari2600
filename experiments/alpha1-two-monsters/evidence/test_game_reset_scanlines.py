#!/usr/bin/env python3
"""F6 GAME RESET regression: real 6502 ROM in synthetic RIOT/WSYNC model.

Asserts 262 scanlines even when F2 reset is held and checks state reload.
This is NOT independent Stella/TIA verification.
"""
import sys
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import frame_timing as ft

A=ft.syms
results={}
for name,pressed in [
    ('one_frame',{9}),
    ('two_frames',{9,10}),
    ('five_held_frames',set(range(9,14))),
    ('twenty_held_frames',set(range(9,29))),
    ('two_separate_presses',{9,10,23,24})
]:
    snapshots=[]
    def inputs(m,n):
        if n==9:
            for key,v in [('PlayerX',105),('PlayerY',113),('Dead',42),('Captured',1),
                          ('MinBin',7),('SecBin',27)]:
                m.ram[A[key]&127]=v
        if n==10:
            snapshots.append({key:m.ram[A[key]&127] for key in
               ('PlayerX','PlayerY','Dead','Captured','MinBin','SecBin','TipRow')})
        m.reset=0 if n in pressed else 1
    lengths=ft.run(lambda m:None,frames=75,input_fn=inputs)
    assert len(lengths)==75
    assert all(n==262 for n in lengths),(name,[(i,n) for i,n in enumerate(lengths) if n!=262])
    if name!='two_separate_presses':
        assert len(snapshots)==1,(name,snapshots)
        snap=snapshots[0]
        assert snap['PlayerX']==76 and snap['PlayerY']==90,(name,snap)
        assert snap['Dead']==0 and snap['Captured']==0,(name,snap)
        assert snap['MinBin']==0 and snap['SecBin']==0,(name,snap)
        assert snap['TipRow']==255,(name,snap)
    results[name]={'tested_frames':len(lengths),'scanlines':sorted(set(lengths)),
                   'state_after_first_reset':snapshots[0]}
print(json.dumps({'status':'PASS','cases':results,
 'scope':'py65 whole-ROM model; actual 6502 instructions, synthetic RIOT and frame boundaries'},indent=2))
