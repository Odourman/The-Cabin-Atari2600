#!/usr/bin/env python3
import sys,gzip,struct,re,json,collections
from pathlib import Path
import numpy as np
D=Path(sys.argv[1]);S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank3.sym').read_text(),re.M)}
T={int(l.split(',')[1]):bytes.fromhex(l.strip().split(',')[3]) for l in (D/'tia.log').open() if l.startswith('CABIN_FRAME,')}
c=collections.Counter();DX=[8,-8,0,0,6,6,-6,-6]
with gzip.open(D/'p1-mask.gz','rb') as f:
 for i in range(1,2411):
  idx=struct.unpack('<Q',f.read(8))[0];m=np.frombuffer(f.read(51200),np.uint8).reshape(320,160);assert idx==i
  if i<11:continue
  p=T[i-1];v=lambda k:p[S[k]]
  if v('Dead')>=72:continue
  md=(v('MonDir')+1)&255;sw=v('Swing');j=(md>>1 if sw else md)&1
  if not p[S['HP']+j]:j^=1
  if not(sw and md&1) and p[S['HP']+j]:continue
  if sw:
   c['axe_frames']+=1;ax=v('GirlX')+DX[v('SwingAim')]
   c['right_edge']+=ax>=94;c['left_edge']+=ax<0
   c['outside_pixels']+=int(m[:78].sum()+m[178:].sum()+m[78:178,:28].sum()+m[78:178,132:].sum())
print('FRESH_EDGE',D.name,json.dumps(dict(c)),flush=True);(D/'edge-fresh.json').write_text(json.dumps(dict(c),indent=2));assert c['right_edge'] and not c['outside_pixels']
