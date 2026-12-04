#!/usr/bin/env python3
from pathlib import Path
import numpy as np,sys,json,gzip,struct,collections
D=Path(sys.argv[1]);variant=sys.argv[2];fonts=[[7,5,5,5,7],[2,3,2,2,7],[7,4,7,1,7],[7,4,7,4,7],[5,5,7,4,4],[7,1,7,4,7],[7,1,7,5,7],[7,4,4,4,4],[7,5,7,5,7],[7,5,7,4,7]]
C=collections.Counter();bad=[]
with gzip.open(D/'native-frames.gz','rb') as f:
 size=struct.unpack('<I',f.read(4))[0];assert size==51200
 for n in range(1,12011):
  idx,cy,s=struct.unpack('<QQQ',f.read(24));assert idx==n;a=np.frombuffer(f.read(size),np.uint8).reshape(320,160)
  if n<11:continue
  t=n-11;panel='hud' if t<6000 else 'result';m,sec=divmod(t%6000,60);digits=[m//10,m%10,sec//10,sec%10]
  blocks=[(15,3,0)] if panel=='hud' else [(92,6,14),(162,6,30)]
  for y0,scale,ink in blocks:
   for col,(x,dig) in enumerate(zip((48,64,96,112),digits)):
    want=np.array([[(ink if fonts[dig][row]&(1<<bit) else (42 if panel=='hud' else 0)) for bit in range(3) for _ in range(4)] for row in range(5) for _ in range(scale)],np.uint8)
    got=a[y0:y0+5*scale,x:x+12];diff=int((got!=want).sum());C[panel+'_digit_blocks']+=1;C[panel+'_bad_pixels']+=diff
    if diff and len(bad)<20:bad.append([n,panel,m,sec,col,diff])
  C[panel+'_frames']+=1
  if panel=='hud':C['row14_seam_pixels']+=int(np.sum(a[14,:]!=42))
out={'counts':dict(C),'first_bad':bad,'oracle':fonts}
(D/'glyph-audit.json').write_text(json.dumps(out,indent=2));print('GLYPHS',json.dumps(out),flush=True)
assert C['hud_frames']==6000 and C['result_frames']==6000 and not C['hud_bad_pixels'] and not C['result_bad_pixels']
if variant=='B':assert not C['row14_seam_pixels']
