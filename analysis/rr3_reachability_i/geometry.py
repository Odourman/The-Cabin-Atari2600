"""Exact ROM table decoder, no ROM modifications. Derive conservative union bounds."""
import sys,json,collections
from pathlib import Path
D=Path(__file__).parent;sys.path.insert(0,str(D.parent/'audit'));import model as m

def r(b,n,i=0):return m.ROM[b*4096+(m.S[b][n]&4095)+i]
def axe(y,phase,dy):
 c=r(3,'CLAYClass',y)+phase;s=r(3,'CLARowSel',c);offset=r(3,'CLARowOff',s)+dy+18;v=r(3,'CLAData0' if s<9 else 'CLAData1',offset);return r(3,'CLADictLo',v)+256*r(3,'CLADictHi',v)
def body(y,context,dy):
 c=r(1,'CLClassY',y);off=r(1,'CLClassOff',c)+dy+18;v=r(1,'CLMap0' if c<8 else 'CLMap1',off);g=context//4;t=r(1,'CLVec'+str(g),v+context-g*4);return r(1,'CLDictLo',t)+256*r(1,'CLDictHi',t)
# Contexts are phase 0,4,8 with walk and facing bits (12 total). For reflected enemy context xor 1 and dx reflected.
out={}
for name,fn,phases,ys in [('axe',axe,range(3),range(-18,8)),('body',body,range(12),range(-18,12))]:
 u=[];i=0
 for dy in ys:
  masks=[fn(y,p,dy) for y in range(84) for p in phases];union=0
  for v in masks:union|=v;i+=1
  xs=[j-12 for j in range(15) if union&(1<<j)]; u.append(dict(dy=dy,mask=union,min=min(xs,default=None),max=max(xs,default=None),holes=[x for x in range(min(xs),max(xs)+1) if not union&(1<<(x+12))] if xs else []))
 out[name]=dict(rows=u,contexts=i)
print(json.dumps(out,indent=2));(D/'geometry.json').write_text(json.dumps(out,indent=2))
