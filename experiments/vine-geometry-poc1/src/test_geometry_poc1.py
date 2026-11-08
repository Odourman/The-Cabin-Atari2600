#!/usr/bin/env python3
"""Bounded host-side invariants for VINE-GEOMETRY-PoC1; no ROM claims."""
from vine_geometry_poc1 import Field
import json,random
n_seeds=256
n_attempts=0
n_cuts=0
max_cells=0
min_growth=999
for seed in range(n_seeds):
    f=Field(seed)
    rng=random.Random(seed+50000)
    for step in range(240):
        for i in (0,1):
            f.grow(i)
            n_attempts+=1
        if step in (42,87,132,181,231):
            for i,v in enumerate(f.vines):
                if len(v.cells)>=2:
                    point=[1,len(v.cells)//2,len(v.cells)-1][step%3]
                    f.cut(i,point)
                    n_cuts+=1
        max_cells=max(max_cells,sum(len(v.cells) for v in f.vines))
    min_growth=min(min_growth,min(v.growth_steps for v in f.vines))
    f._check()
assert min_growth>=2,('worst-seed stagnation',min_growth)
print(json.dumps({'result':'PASS','test_type':'pure Python oracle, NOT executable Atari 2600 evidence',
                  'seeds':n_seeds,'growth_attempts':n_attempts,'cuts_checked':n_cuts,
                  'maximum_simultaneous_cells':max_cells,'minimum_steps_per_vine':min_growth,
                  'invariants':['no two vines share a cell','no branch or 4-neighbour loop',
                   'no touching other vine','stable roots at black windows',
                   '24-byte occupancy matches path','cut retains root and removes tail']},indent=2))