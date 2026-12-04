#!/usr/bin/env python3
"""Explicit directed RAM fixtures, not natural play. Every horizontal boundary
coordinate crossed with all eight aims and representative vertical clips/hinges;
all legal vertical origins also covered at center by all aims."""
import sys,itertools,json,hashlib
from pathlib import Path
seed=Path(sys.argv[1]).read_bytes()[:117];out=Path(sys.argv[2]);assert len(seed)==117
xs=list(range(9))+list(range(86,97))+[48];ys=[0,1,7,8,23,24,25,32,39,40,41,42,49,56,80,81,87,88]
cases=list(itertools.product(xs,ys,range(8)))
cases+= [(48,y,a) for y in range(89) if y not in ys for a in range(8)]
data=[];rows=[]
for i,(x,y,a) in enumerate(cases):
 b=bytearray(seed)
 for addr,val in [(0x8c,x),(0x8d,y),(0x90,0),(0x97,a),(0x99,a),(0xdd,6),(0xc0,1),(0xc1,0),(0xc5,0),(0xc6,0),(0xcb,255),(0xcc,255),(0xcd,i%2),(0xce,(i//2)%2),(0x94,6),(0x93,0),(0xdc,0),(0xdb,8 if a in (1,6,7) else 0),(0xc4,15)]:b[addr-128]=val
 data.append(b);rows.append([11+i,x,y,a])
raw=b''.join(data);out.write_bytes(raw);out.with_suffix('.json').write_text(json.dumps(rows));print('EDGE_FIXTURES',len(rows),hashlib.sha256(raw).hexdigest())
