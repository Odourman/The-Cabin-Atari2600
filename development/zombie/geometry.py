"""Compare the assembled art to A2 for every relative contact/axe offset."""
from collections import Counter
import itertools
import json
from pathlib import Path
import re
import sys

root=Path(sys.argv[1])
variants=json.loads((root/'builds.json').read_text())
shifts=list(itertools.product(range(-15,13),range(-18,15)))
def cells(rows, scale=1, phase=0, flip=False):
    return [(1<<(scale*c+phase+k), y) for y,row in enumerate(rows)
            for c in range(8) if row & (1<<(c if flip else 7-c)) for k in range(scale)]
def equivalent_coverage(monster, other, width, height, inclusive=False):
    m=[0]*16
    for bit,y in monster:
        m[y] |= bit
    om=[0]*height
    for bit,y in other:
        om[y] |= bit
    outcomes=set()
    for dx,dy in shifts:
        logical=(dx+5<width and dx+13>0 and dy<height and dy+16>0)
        if inclusive:
            logical=(dx+5<=width-1 and dx+13>0 and dy<=height-1 and dy+16>0)
        hit=False
        for line in range(max(0,dy),min(height,dy+16)):
            land=m[line-dy]
            if ((land<<dx) if dx>=0 else (land>>(-dx)))&om[line]:
                hit=True
                break
        assert not hit or logical
        if logical:
            outcomes.add((dx,dy,hit))
    return outcomes
summaries={}
store={}
for variant in variants:
    rom=(root/variant/'TheCabin_NTSC_F6.bin').read_bytes()
    syms=(root/variant/'fullgame/build/bank0.sym').read_text()
    offsets=[int(re.search(fr'^Sprite{i}\s+([0-9a-f]+)',syms,re.I|re.M)[1],16)-0xf000 for i in range(7)]
    data={}
    for pose,flip in itertools.product(range(2),range(2)):
        start=offsets[5+pose]
        mask=cells(rom[start:start+16],2,1,flip)
        for girl,gf in itertools.product(range(3),range(2)):
            g=offsets[girl]
            data['body',pose,flip,girl,gf]=equivalent_coverage(mask,cells(rom[g:g+12],flip=gf),8,12)
        # The exact logical 8x8 damage rectangle; this is a reach proxy, not the physical axe mask.
        data['axe',pose,flip]=equivalent_coverage(mask,cells([255]*8),8,8,True)
    if variant=='A2':
        store=data
    summary=Counter()
    for key, got in data.items():
        typ=key[0]
        summary[f'{typ}_legal']+=len(got)
        summary[f'{typ}_empty']+=sum(not item[2] for item in got)
        summary[f'{typ}_new_empty']+=sum(not item[2] for item in got-store[key])
        summary[f'{typ}_old_empty_improved']+=sum(item[2] for item in got-store[key])
        assert {(x,y) for x,y,_ in got}=={(x,y) for x,y,_ in store[key]}
    summaries[variant]=dict(summary)
(root/'geometry.json').write_text(json.dumps(summaries,indent=2)+'\n')
print(json.dumps(summaries,indent=2))
