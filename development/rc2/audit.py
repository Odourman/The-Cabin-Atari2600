#!/usr/bin/env python3
"""Pair actual native raw masks, framebuffer, RAM, audio, timing. No coordinate
whitelist for graphics: expected candidate mask = baseline mask intersect floor,
only when baseline scheduler selected axe. Changed GRP1 values must be subsets."""
import sys,gzip,struct,collections,json,csv,hashlib,re
from pathlib import Path
import numpy as np
B,D=map(Path,sys.argv[1:3]);n=int(sys.argv[3]);kind=sys.argv[4]
def telemetry(d):
 t={};polls={};audio={};pending=[];sounds=[];inject=[]
 for l in (d/'tia.log').open():
  if l.startswith('HEALTH_TIMINT,'):pending.append(tuple(map(int,l.split(',')[1:])))
  elif l.startswith('CABIN_AUDIO,'):
   _,reg,val,cy=l.strip().split(',');sounds.append((reg,int(val),int(cy)))
  elif l.startswith('CABIN_FIXTURE,'):inject.append(int(l.split(',')[1]))
  elif l.startswith('CABIN_FRAME,'):
   _,i,sc,h=l.strip().split(',');i=int(i);t[i]=(int(sc),bytes.fromhex(h));polls[i]=pending;audio[i]=sounds;pending=[];sounds=[]
 return t,polls,audio,inject
T,P,A,I=telemetry(B);U,Q,C,J=telemetry(D);S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank3.sym').read_text(),re.M)}
floor=np.zeros((320,160),bool);floor[78:178,28:132]=True
if kind=='fixture':
 assert I==J==list(range(11,11+n))
 seed=Path(sys.argv[5]).read_bytes();assert len(seed)==117*n
else:
 assert not I and not J
 ids=set(int(r['frame']) for r in csv.DictReader((D/'frame-manifest.csv').open()))
 assert len(ids)==n and ids==set(range(11,11+n))
counts=collections.Counter();delta=collections.Counter();ramdelta=collections.Counter();examples=[];removed=[];maxvb=maxos=0
def actor(p):
 v=lambda k:p[S[k]]
 if v('Dead')>=72:return 'result'
 md=(v('MonDir')+1)&255;sw=v('Swing');i=(md>>1 if sw else md)&1
 if not p[S['HP']+i]:i^=1
 if not(sw and md&1) and p[S['HP']+i]:return 'monster'
 return 'axe' if sw else 'empty'
for f,(sc,_) in U.items():
 if f<=3:continue
 assert sc==262,(D,f,sc)
 assert len(Q[f])==2,(D,f,Q[f])
 vb,os=Q[f];assert vb[1]<=2600 and os[1]<=2150 and not (vb[3]|os[3])&128,(D,f,vb,os)
 maxvb=max(maxvb,vb[1]);maxos=max(maxos,os[1]);counts['measured_frames']+=1
with gzip.open(B/'native-frames.gz','rb') as g,gzip.open(D/'native-frames.gz','rb') as f,gzip.open(B/'p1-mask.gz','rb') as mg,gzip.open(D/'p1-mask.gz','rb') as mf:
 assert f.read(4)==g.read(4)==struct.pack('<I',51200)
 for i in range(1,n+11):
  h=struct.unpack('<QQQ',f.read(24));oh=struct.unpack('<QQQ',g.read(24));x=np.frombuffer(f.read(51200),np.uint8).reshape(320,160);y=np.frombuffer(g.read(51200),np.uint8).reshape(320,160)
  mi=struct.unpack('<Q',mf.read(8))[0];omi=struct.unpack('<Q',mg.read(8))[0];mx=np.frombuffer(mf.read(51200),np.uint8).reshape(320,160).astype(bool);my=np.frombuffer(mg.read(51200),np.uint8).reshape(320,160).astype(bool)
  assert h[0]==oh[0]==mi==omi==i
  if i<11:continue
  p=seed[(i-11)*117:(i-10)*117] if kind=='fixture' else T[i-1][1]
  act=actor(p);counts[act]+=1
  want=my&floor if act=='axe' else my
  cut=my&~want;pix=x!=y
  errs=[]
  if not np.array_equal(mx,want):errs.append(('mask',int((mx!=want).sum())))
  if np.any(pix&~cut):errs.append(('unexpected_pixel',np.argwhere(pix&~cut)[:10].tolist()))
  if h!=oh:errs.append(('frame_counter',h,oh))
  if A[i]!=C[i]:errs.append(('audio',A[i],C[i]))
  if P[i][1]!=Q[i][1]:errs.append(('overscan',P[i][1],Q[i][1]))
  old=T[i][1];new=U[i][1]
  for j,(a,b) in enumerate(zip(old,new)):
   if a==b:continue
   ramdelta[hex(j+128)]+=1
   # Only final RenderMask alias may persist, only axe frames, subset of old.
   if not (j+128==0xe2 and act=='axe' and (b&a)==b):errs.append(('ram',hex(j+128),a,b))
  delta[Q[i][0][1]-P[i][0][1]]+=1
  counts['inside_axe_pixels']+=int((my&floor).sum()) if act=='axe' else 0
  counts['outside_axe_before']+=int(cut.sum());counts['outside_axe_after']+=int((mx&~floor).sum()) if act=='axe' else 0
  counts['pixel_changes']+=int(pix.sum());counts['frames']+=1
  if cut.any():removed.append({'frame':i,'pixels':np.argwhere(cut).tolist(),'visible_changes':int(pix.sum()),'x':p[S['GirlX']],'y':p[S['GirlY']],'aim':p[S['SwingAim']]})
  if errs:examples.append([i,act,errs])
out={'counts':dict(counts),'removed':removed,'unexpected_count':len(examples),'unexpected_examples':examples[:100],'ram_delta_counts':dict(ramdelta),'vb_delta_histogram':dict(delta),'max_vblank':maxvb,'max_overscan':maxos}
if kind=='natural':
 a=(B/'audio-trim.s16').read_bytes();b=(D/'audio-trim.s16').read_bytes();out['pcm_equal']=a==b;out['pcm_bytes']=len(b)
(D/'rc2-pair.json').write_text(json.dumps(out,indent=2));print('RC2_PAIR',D.name,json.dumps({k:v for k,v in out.items() if k not in ('removed','unexpected_examples')},default=str),flush=True)
assert not examples,(D,examples[:3])
assert not counts['outside_axe_after']
if kind=='natural':assert out['pcm_equal'] and [q['frame'] for q in removed]==[3964,3966,3968,3978,3980,3982,3992,3994,3996] and counts['outside_axe_before']==54
