"""A2-relative geometric fairness against the inherited Stella-checked P1 sampling model."""
from pathlib import Path
import itertools
from collections import Counter
import json
import re
import sys

import numpy as np

root=Path(sys.argv[1])
variants=json.loads((root/'builds.json').read_text())
symbol_text=(root/'A2/fullgame/build/bank0.sym').read_text()
base=(root/'A2/TheCabin_NTSC_F6.bin').read_bytes()

def make_rows(data, scale, phase, flip):
    return [sum((((1<<scale)-1)<<(scale*c+phase)) for c in range(8)
                if line & (128>>(7-c if flip else c))) for line in data]

girls=[]
for idx,flip in itertools.product(range(3),range(2)):
    offset=int(re.search(fr'^Sprite{idx}\s+([0-9a-f]+)',symbol_text,re.I|re.M)[1],16)-0xf000
    girls.append(np.array(make_rows(base[offset:offset+12],1,0,flip)))
targets={'body':girls,'axe':[np.full(8,255)]}
out={}
for kind,objects in targets.items():
    indices=[]
    for y,dy,dx in itertools.product(range(84),range(-18,16),range(-15,8)):
        if 0<=y-dy<=(88 if kind=='body' else 92):
            indices.append((y,dy,dx))
    my,dy,dx=np.asarray(indices).T
    h=len(objects[0])
    legal=(dx+5<8)&(dx+13>0)&(dy<h)&(dy+16>0)
    # P0 or axe occurs h rows starting at absolute y=my-dy.
    display=np.arange(100)[None,:]-my[:,None]+dy[:,None]
    within=(display>=0)&(display<h)
    display=np.clip(display,0,h-1)
    src=((np.arange(100)-1)//2*2+1)
    src[41:43]=39
    relative=src[None,:]-my[:,None]
    p1valid=(relative>=0)&(relative<16)&(np.arange(100)[None,:]!=0)
    relative=np.clip(relative,0,15)
    totals={k:Counter() for k in variants}
    for pose,flip in itertools.product(range(2),range(2)):
        original=[]
        for k,entry in variants.items():
            source=np.array(make_rows([int(v,16) for v in entry['bitmap'][pose] for _ in range(2)],2,1,flip))
            bits=np.where(p1valid,source[relative],0)
            moved=np.where(dx[:,None]>=0,bits<<np.maximum(dx[:,None],0),bits>>np.maximum(-dx[:,None],0))
            for obj_idx,obj in enumerate(objects):
                hit=np.any(within & ((moved&obj[display])!=0),axis=1)
                if k=='A2':
                    original.append(hit)
                ref=original[obj_idx]
                totals[k].update(logical=int(legal.sum()),empty=int((legal&~hit).sum()),
                                 new_empty=int((legal&ref&~hit).sum()),
                                 recovered=int((legal&~ref&hit).sum()),
                                 visual_outside_logic=int((~legal&hit).sum()),
                                 new_visual_outside_logic=int((~legal&hit&~ref).sum()))
    out[kind]={k:dict(v) for k,v in totals.items()}
(root/'raster-geometry.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
