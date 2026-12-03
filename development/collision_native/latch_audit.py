"""Independent field-local TIA diagnostic against rendered P1 mask and exact P0
pose bytes. Sticky latch is reported, not used as gameplay oracle. No hidden actor
is inferred from TIA hardware registers."""
from pathlib import Path
import sys,re,csv,collections,gzip,struct,json
import numpy as np
D=Path(sys.argv[1])
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank3.sym').read_text(),re.M)}
B={m[1]:int(m[2],16)-0xf000 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank0.sym').read_text(),re.M)}
rom=(D/'TheCabin_NTSC_F6.bin').read_bytes()
T={}; L={}
for l in (D/'tia.log').read_text().splitlines():
 if l.startswith('CABIN_FRAME,'):
  _,n,sc,h=l.split(',');T[int(n)]=(int(sc),bytes.fromhex(h))
 elif l.startswith('CABIN_CLATCH,'):
  _,n,sticky,fresh,bits=l.split(',');L[int(n)]=(int(sticky),int(fresh),int(bits))
def v(r,k,i=0):return r[S[k]+i]
frames={int(r['frame']) for r in csv.DictReader((D/'frame-manifest.csv').open())}
counts=collections.Counter(); witnesses=[]
with gzip.open(D/'p1-mask.gz','rb') as f:
 for n in range(1,max(frames)+1):
  idx=struct.unpack('<Q',f.read(8))[0];raw=f.read(51200);assert idx==n and len(raw)==51200
  if n not in frames:continue
  assert n in L and n-1 in T
  p=T[n-1][1];r=T[n][1];sticky,fresh,bits=L[n];counts['frames']+=1
  counts['sticky_P0P1']+=bool(sticky&128);counts['fresh_field_P0P1']+=bool(fresh)
  if v(p,'Dead'):continue
  md=(v(p,'MonDir')+1)&255;sw=v(p,'Swing')
  if sw and md&1:kind='axe'
  else:
   i=(md>>1 if sw else md)&1
   if not v(p,'HP',i):i^=1
   kind='monster' if v(p,'HP',i) else 'axe' if sw else 'empty'
  if kind!='monster':
   counts[kind+'_frames']+=1;counts[kind+'_latch']+=bool(fresh);continue
  counts['monster_frames']+=1
  x,y=v(p,'GirlX')+31,v(p,'GirlY')+78
  pose=1+((v(p,'Tick')>>3)&1) if v(p,'Walk') else 0
  b=rom[B['Sprite'+str(pose)]:B['Sprite'+str(pose)]+12]
  bm=np.array([[bool(z&(128>>i)) for i in range(8)] for z in b],bool)
  if v(p,'Facing')&8:bm=bm[:,::-1]
  p1=np.frombuffer(raw,np.uint8).reshape(320,160).astype(bool)
  overlap=bool(np.any(p1[y:y+12,x:x+8]&bm))
  counts['monster_pixel_overlap']+=overlap;counts['monster_field_latch']+=bool(fresh)
  counts['monster_agreement']+=overlap==bool(fresh)
  if overlap!=bool(fresh):
   counts['monster_disagreement']+=1
   if len(witnesses)<30:witnesses.append({'frame':n,'pixel_overlap':overlap,'fresh_field':fresh,'sticky':sticky,'bits':bits})
summary={'counts':dict(counts),'witnesses':witnesses,'scope':'field-local diagnostic observation in native Stella; CXPPMM sticky hardware state not cleared; no inference for nonrendered monsters; discrepancies reported, not silently discarded'}
(D/'latch-audit.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
assert counts['frames']==18000 and counts['monster_frames']>0
