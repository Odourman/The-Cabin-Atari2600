#!/usr/bin/env python3
"""Full original-vs-fixed F6 CPU/RIOT frame regression of capture/escape timing.
Both use the same real 6502 frame loop, with synthetic RIOT/WSYNC hardware.
"""
import argparse,collections,json
from pathlib import Path
import frame_timing as ft

A=ft.syms
p=argparse.ArgumentParser()
p.add_argument('--baseline-rom',required=True)
p.add_argument('--candidate-rom',default=str(Path(__file__).resolve().parents[1]/'build'/'TheCabin_NTSC_F6.bin'))
opt=p.parse_args()
def simulate(path):
    ft.rom=Path(path).read_bytes()
    trace=[]
    def sv(m,k,v,o=0):m.ram[(A[k]+o)&127]=v
    def rv(m,k,o=0):return m.ram[(A[k]+o)&127]
    def setup(m):
        for k,v in [('PlayerX',76),('PlayerY',46),('TipRow',0),('TipCol',8),
                    ('Captured',0),('EscapeCount',0),('GirlBlock',0),
                    ('Grace',0),('CutCell',255),('GrowTimer',200)]:
            sv(m,k,v)
        sv(m,'TipRow',255,1);sv(m,'CutCell',255,1)
        sv(m,'VineMap',16,1)
    def inputs(m,n):
        m.swcha=0xFF if n<4 else 0x7F   # right held immediately after capture
        m.fire=0 if n in (12,22,32) else 0x80
        trace.append({'frame':n,'x':rv(m,'PlayerX'),'captured':rv(m,'Captured'),
                      'girl_block':rv(m,'GirlBlock'),'escapes':rv(m,'EscapeCount'),
                      'cut_cell':rv(m,'CutCell'),'grace':rv(m,'Grace'),
                      'dead':rv(m,'Dead')})
    lines=ft.run(setup,frames=75,input_fn=inputs)
    assert lines==[262]*75,(path,collections.Counter(lines))
    return {r['frame']:r for r in trace}

base=simulate(opt.baseline_rom)
new=simulate(opt.candidate_rom)
assert base[4]['captured']==1 and base[4]['girl_block']==0,base[4]
assert base[5]['x']==77,('old captured player should exhibit one bad move',base[5])
assert new[4]['captured']==1 and new[4]['girl_block']==15,new[4]
assert new[5]['x']==76,('new captured player moved',new[5])
for n in range(5,33):
    assert new[n]['captured']==1 and new[n]['x']==76,(n,new[n])
for n,v in ((13,1),(23,2),(33,3)):
    assert new[n]['escapes']==v,(n,new[n])
assert new[33]['captured']==0 and new[33]['cut_cell']==8 and new[33]['grace']==45,new[33]
assert new[34]['cut_cell']==255,('retraction not completed',new[34])
assert all(x['dead']==0 for x in new.values()),'unexpected death in forced scenario'
print(json.dumps({'status':'MODEL_PASS','frames_per_rom':75,
  'baseline_bad_next_frame':base[5],'fixed_first_block':new[4],
  'fixed_first_post_capture_frame':new[5],
  'fresh_presses_to_free':[new[i] for i in (13,23,33)],
  'retraction_frame':new[34],
  'scanlines':262,'scope':'real banked F6 code, synthetic RIOT/TIA timing model'},indent=2))
