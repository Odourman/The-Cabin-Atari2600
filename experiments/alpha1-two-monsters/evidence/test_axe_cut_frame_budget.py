#!/usr/bin/env python3
"""Regression: long F6 game simulation with monster spawn + repeated axe swings.

The previous version fails NTSC 262-line budget after a door spawns a monster.
Test both versions under identical joystick/fire inputs. This checks the
synthetic py65 CPU/RIOT timing model ONLY; later native Stella TIA check needed.
"""
import argparse,collections,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE/'evidence'))
import frame_timing as ft
p=argparse.ArgumentParser()
p.add_argument('--baseline-rom',required=True)
p.add_argument('--candidate-rom',default=str(HERE/'build/TheCabin_NTSC_F6.bin'))
opts=p.parse_args()

def input_fn(m,n):
    if n<300 or n>=1020:m.swcha=0xFF
    elif n<480:m.swcha=0x7F
    elif n<660:m.swcha=0xEF
    elif n<840:m.swcha=0xBF
    else:m.swcha=0xDF
    m.fire=0 if 1020<=n<=1380 and n%22<11 else 0x80

def run(rom):
    ft.rom=Path(rom).read_bytes()
    result=ft.run(lambda m:None,frames=1600,input_fn=input_fn)
    bad=[(i+1,v) for i,v in enumerate(result) if v!=262]
    return {'frames':len(result),'histogram':dict(sorted(collections.Counter(result).items())),
            'non262_count':len(bad),'non262_first30':bad[:30]}

base=run(opts.baseline_rom)
candidate=run(opts.candidate_rom)
assert base['non262_count']>0,('Baseline unexpectedly has no axe+monster budget error',base)
assert candidate['non262_count']==0,('Candidate still violates 262-line budget',candidate)
print(json.dumps({'status':'MODEL_PASS','baseline':base,'optimized':candidate,
                  'scope':'synthetic 6502/RIOT model, not actual Stella/TIA or hardware'},indent=2))
