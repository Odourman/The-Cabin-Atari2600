#!/usr/bin/env python3
"""Read-only replay reclassification: python replay_audit.py BASE/natural A/natural B/natural. Retains initial narrow-checker failure; verifies constrained classes."""
import gzip,struct,numpy as np,collections,json,sys
from pathlib import Path
B,A,D=map(Path,sys.argv[1:4])
def ram(d):
 return {int(l.split(',')[1]):bytes.fromhex(l.strip().split(',')[3]) for l in (d/'tia.log').open() if l.startswith('CABIN_FRAME,')}
T,U,V=ram(B),ram(D),ram(A);ids=range(11,18011)
assert all(T[i]==U[i]==V[i] for i in ids)
assert all((d/'audio-trim.s16').read_bytes()==(B/'audio-trim.s16').read_bytes() for d in [A,D])
cat=collections.Counter();extended=[];reset=[];cross=collections.Counter()
with gzip.open(D/'native-frames.gz','rb') as f,gzip.open(B/'native-frames.gz','rb') as g,gzip.open(A/'native-frames.gz','rb') as h,gzip.open(D/'p1-mask.gz','rb') as m,gzip.open(B/'p1-mask.gz','rb') as o,gzip.open(A/'p1-mask.gz','rb') as p:
 assert f.read(4)==g.read(4)==h.read(4)==struct.pack('<I',51200)
 for i in range(1,18011):
  headers=[struct.unpack('<QQQ',z.read(24)) for z in (f,g,h)]
  a,b,c=[np.frombuffer(z.read(51200),np.uint8).reshape(320,160) for z in (f,g,h)]
  mids=[struct.unpack('<Q',z.read(8))[0] for z in (m,o,p)]
  masks=[z.read(51200) for z in (m,o,p)]
  if i<11:continue
  assert headers[0]==headers[1]==headers[2] and headers[0][0]==i
  assert mids==[i]*3 and masks[0]==masks[1]==masks[2]
  x=np.where(a[134]!=b[134])[0].tolist()
  if x:
   assert x in [list(range(16,20)),list(range(16,24))]
   assert np.all(b[134,x]==36) and np.all(a[134,x]==42)
   assert np.array_equal(a[134],c[134])
   cat['seam_pixels']+=len(x);cat['seam_frames']+=1
   cp=T[i-1][0x1b]+56>=256;cc=T[i][0x1b]+56>=256
   assert (len(x)==8)==(cp or cc)
   cross[(len(x),cp,cc)]+=1
   if len(x)==8:extended.append(i)
  y=np.where(a[14]!=b[14])[0].tolist()
  if y:
   assert y==list(range(10)) and np.all(a[14,:]==42)
   assert np.all(b[14,y]==34) or np.all(b[14,y]==0)
   if np.all(b[14,y]==0):
    assert T[i-2][0x41]>=72 and T[i-1][0x41]==0 and T[i][0x41]==0
    reset.append(i);cat['reset_hud_pixels']+=10
   else:cat['normal_hud_pixels']+=10
  d=(a!=b);d[14,:10]=False;d[134,16:24]=False;assert not d.any()
  d=(c!=b);d[134,16:24]=False;assert not d.any()
assert cat=={'normal_hud_pixels':169520,'seam_pixels':3308,'seam_frames':765,'reset_hud_pixels':120}
assert len(extended)==62 and len(reset)==12
print(json.dumps({'counts':dict(cat),'additional_second_bit_frames':extended,'reset_frames':reset,'cross_observed_pre_post_pointer_counts':[[*k,c] for k,c in cross.items()],'full_ram_equal':18000,'p1_masks_equal':18000,'pcm_bit_exact':True},indent=2))
