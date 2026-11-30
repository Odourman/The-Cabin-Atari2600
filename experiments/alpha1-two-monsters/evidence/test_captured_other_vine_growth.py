#!/usr/bin/env python3
"""Real 6502 full-F6 scenario: captured top girl MUST NOT starve bottom vine.

The top tip sits against girl at y46. Bottom vine timer is 5. In the
pre-fix ROM the 4 unnecessary DirStrip calls consume VBlank, leaving
GrowTimer+1 stuck at 1 forever while girl is captured. This tests for
progress without altering growth rates. CPU/RIOT model, not native TIA.
"""
from pathlib import Path
import argparse,json,collections
import frame_timing as ft

A=ft.syms
parser=argparse.ArgumentParser()
parser.add_argument('--baseline-rom',required=True)
parser.add_argument('--candidate-rom',default=str(Path(__file__).resolve().parents[1]/'build/TheCabin_NTSC_F6.bin'))
args=parser.parse_args()

def simulate(rom,y=46,cap=1):
    ft.rom=Path(rom).read_bytes()
    trace=[]
    def put(m,k,v,i=0):m.ram[(A[k]+i)&127]=v
    def get(m,k,i=0):return m.ram[(A[k]+i)&127]
    def seed(m):
        for k,v in [('PlayerX',76),('PlayerY',y),('TipRow',0),('TipCol',8),
                    ('Captured',cap),('Grace',0),('EscapeCount',0),
                    ('GirlBlock',15 if cap else 0),('CutCell',255),
                    ('GrowTimer',210),('VineDir',2)]:
            put(m,k,v)
        put(m,'TipRow',255,1);put(m,'CutCell',255,1)
        put(m,'GrowTimer',5,1);put(m,'VineDir',3,1)
        put(m,'VineMap',16,1)
    def inputs(m,n):
        m.swcha=0xFF;m.fire=0x80
        trace.append({'frame':n,'captured':get(m,'Captured'),
                      'top_tip_row':get(m,'TipRow'),
                      'bottom_tip_row':get(m,'TipRow',1),
                      'bottom_timer':get(m,'GrowTimer',1),
                      'girl_block':get(m,'GirlBlock')})
    lines=ft.run(seed,frames=180,input_fn=inputs)
    assert all(l==262 for l in lines),(collections.Counter(lines),str(rom))
    began=next((t['frame'] for t in trace if t['bottom_tip_row']!=255),None)
    return {'first_bottom_growth_frame':began,'last':trace[-1],
            'frames':len(lines),'scanlines':sorted(set(lines)),
            'captured_frames':sum(t['captured']==cap for t in trace[4:120])}

base=simulate(args.baseline_rom)
fixed=simulate(args.candidate_rom)
control=simulate(args.candidate_rom,y=90,cap=1)
assert base['first_bottom_growth_frame'] is None,('baseline no longer reproduces starvation',base)
assert fixed['first_bottom_growth_frame'] is not None and fixed['first_bottom_growth_frame']<45,('captured player still starves other vine',fixed)
assert control['first_bottom_growth_frame'] is not None,('bottom vine does not grow in free-VBlank control',control)
assert fixed['last']['top_tip_row']==0,('captured vine unexpectedly grew',fixed)
assert fixed['captured_frames']>=100,('capture did not persist through stress',fixed)
print(json.dumps({'status':'MODEL_PASS','baseline_starved':base,
                  'fixed_captured_scenario':fixed,'fixed_nonblocked_control':control,
                  'scope':'whole-F6 6502 gameplay with synthetic RIOT/WSYNC, not native Stella TIA'},indent=2))
