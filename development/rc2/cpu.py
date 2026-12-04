#!/usr/bin/env python3
"""69,064 actual assembled ShowAxe + AxeRectX paths, exhaustive physical projection.
Native TIA is a separate test. Projected physical paired rows per HEALTH oracle."""
from pathlib import Path
from py65.devices.mpu6502 import MPU
import sys,re,json,collections,itertools
E=Path(sys.argv[1]);D=[E/'base/fullgame',E/'candidate/fullgame']
def syms(p,i):return {m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(p/f'build/bank{i}.sym').read_text(),re.M)}
S=syms(D[0],3);R=syms(D[0],0);roms=[(p/'build/TheCabin_NTSC_F6.bin').read_bytes() for p in D]
DX=[8,-8,0,0,6,6,-6,-6];DY=[2,2,12,-8,10,-6,10,-6];T=[8,8,9,10,7,7,7,7]
C=collections.Counter();maxcy=[0,0];delta=collections.Counter();origins=set()
def run(rom,x,y,a,flip):
 m=bytearray(65536);m[0xf000:]=rom[12288:]
 m[S['GirlX']]=x;m[S['GirlY']]=y;m[S['SwingAim']]=a;m[S['ObjectFlip']]=flip;m[S['ObjectMask']]=255
 c=MPU(memory=m,pc=S['ShowAxe']);c.sp=255
 while c.pc!=S['ToLogic']:
  c.step();assert c.processorCycles<1000
 assert c.sp==255
 return m,c
def get(m,k):return m[S[k]]
def projected(ax,ay,aim,mask):
 addr=R['Sprite'+str(T[aim])]-0xf000;bm=roms[0][addr:addr+12]
 res=set()
 for line in range(1,100):
  row=(line-1)//2*2+1
  if line in (41,42):row=39
  if 0<=row-ay<len(bm):
   v=bm[row-ay]&mask
   for j in range(8):
    if v & (1<<(j if aim in (1,6,7) else 7-j)):res.add((78+line,31+ax+j))
 return res
for x,y,a in itertools.product(range(97),range(89),range(8)):
 ax=x+DX[a];ay=y+DY[a]
 # Difficulty bit in ObjectFlip is independent of REFP1 bit. Exercise both.
 flip=64 if (x+y+a)&1 else 0
 results=[run(rom,x,y,a,flip) for rom in roms]
 (m,c),(n,d)=results
 for i in range(128,245):
  if i!=S['ObjectMask']:assert m[i]==n[i],(x,y,a,i,m[i],n[i])
 assert (c.a,c.x,c.y,c.p&0xcf)==(d.a,d.x,d.y,d.p&0xcf),(x,y,a,c.p,d.p)
 # Independently validate logical clipped rectangle and empty sentinel.
 empty=not(-7<=ax<=103 and -7<=ay<=99)
 assert (get(m,'RectX')==255)==empty
 if empty:
  assert get(m,'ObjectType')==255 and get(n,'ObjectType')==255
  C['empty_logical']+=1
 else:
  assert [get(m,k) for k in ('RectX','RectY','RectW','RectH')]==[max(0,ax),max(0,ay),min(104,ax+8)-max(0,ax)-1,min(100,ay+8)-max(0,ay)-1]
  assert get(m,'ObjectType')==T[a] and get(m,'ObjectX')==ax&255 and (get(m,'ObjectFlip')&8)==8*(a in (1,6,7))
  yy=ay if a<4 else ay&~1 if a&1 else ay|1
  assert get(m,'ObjectY')==yy&255
  old=get(m,'ObjectMask');new=get(n,'ObjectMask')
  w=min(104,ax+8)-max(ax,0)
  valid=[j for j in range(8) if (j>=8-w if ax<0 else j<w)]
  old_expected=sum(1<<(j if a in (1,6,7) else 7-j) for j in valid)
  expected=sum(1<<(j if a in (1,6,7) else 7-j) for j in valid if 28<=31+ax+j<=131)
  assert old==old_expected and new==expected,(x,y,a,old,new,expected)
  p=projected(ax,yy,a,old);q=projected(ax,yy,a,new)
  want={z for z in p if 78<=z[0]<178 and 28<=z[1]<132}
  assert q==want,(x,y,a,p^q)
  C['valid_axe']+=1;C['old_outside_pixels']+=len(p-want);C['new_outside_pixels']+=len(q-want);C['cases_with_removed_pixels']+=bool(p-want);C['mask_changed']+=old!=new
  C['retained_inside_pixels']+=len(want);origins.add(ax)
 C['clip_cases']+=1;maxcy[0]=max(maxcy[0],c.processorCycles);maxcy[1]=max(maxcy[1],d.processorCycles);delta[d.processorCycles-c.processorCycles]+=1
assert C['clip_cases']==69064
res={'counts':dict(C),'origins':sorted(origins),'cycles_to_ToLogic_max':maxcy,'delta_cycles_histogram':dict(delta),'projection_scope':'assembled actual mask generation; physical pixel projection from independently validated HEALTH paired-row model, not native exhaustive TIA'}
(E/'clip-proof.json').write_text(json.dumps(res,indent=2));print('RC2_CPU',json.dumps(res),flush=True)
