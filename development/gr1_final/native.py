#!/usr/bin/env python3
"""Actual native P0/P1 pixel oracle, old timing guards, ordinary-input stats.
No fixture data treated as natural gameplay."""
from pathlib import Path
import sys,re,json,gzip,struct,collections,csv,hashlib
import numpy as np
from PIL import Image
D=Path(sys.argv[1]);count=int(sys.argv[2]);kind=sys.argv[3]
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank3.sym').read_text(),re.M)}
B={m[1]:int(m[2],16)-0xf000 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank0.sym').read_text(),re.M)}
rom=(D/'TheCabin_NTSC_F6.bin').read_bytes();paths=json.loads((D/'catalog.json').read_text())['paths']
T={};P={};A={};V={};visible=None;polls=[];audio=[];inject=[]
for l in (D/'tia.log').open():
 if l.startswith('GR_VISIBLE,'):visible=bytes.fromhex(l.strip().split(',')[1])
 elif l.startswith('HEALTH_TIMINT,'):polls.append(tuple(map(int,l.split(',')[1:])))
 elif l.startswith('CABIN_AUDIO,'):
  _,reg,val,cy=l.strip().split(',');audio.append((reg,int(val),int(cy)))
 elif l.startswith('CABIN_FIXTURE,'):inject.append(int(l.split(',')[1]))
 elif l.startswith('CABIN_FRAME,'):
  _,i,sc,h=l.strip().split(',');i=int(i);T[i]=(int(sc),bytes.fromhex(h));P[i]=polls;A[i]=audio;V[i]=visible;visible=None;polls=[];audio=[]
if kind=='fixture':
 assert inject==list(range(11,11+count));seed=Path(sys.argv[4]).read_bytes();assert len(seed)==count*117;ids=set(inject);pal=None
else:
 assert not inject
 ids={int(r['frame']) for r in csv.DictReader((D/'frame-manifest.csv').open())};assert len(ids)==count
 pal=np.array(json.loads((D/'palette.json').read_text()),np.uint8)
c=collections.Counter();bad=[];vbmax=osmax=0;rounds=[];witness={};walk=collections.deque(maxlen=32);clips={};corpseq=[];corpanchor=None
def v(p,k,i=0):return p[S[k]+i]
def gif(seq,name):
 if not seq or pal is None:return
 ims=[Image.fromarray(pal[q]).resize((q.shape[1]*8,q.shape[0]*8),Image.Resampling.NEAREST) for q in seq]
 ims[0].save(D/name,save_all=True,append_images=ims[1:],duration=20,loop=0,disposal=2,optimize=False)
for f,(sc,p) in T.items():
 if f<=3:continue
 assert sc==262,(f,sc);assert len(P[f])==2,(f,P[f])
 vb,os=P[f];vbmax=max(vbmax,vb[1]);osmax=max(osmax,os[1]);c['measured_frames']+=1;c['over2050']+=os[1]>2050
 if vb[1]>2600 or os[1]>2150 or ((vb[3]|os[3])&128):bad.append([f,'budget',vb,os])
def draw_p1(exp,typ,x,y,flip,mask,scale):
 b=rom[B['Sprite'+str(typ)]:B['Sprite'+str(typ)]+(16 if scale==2 else 12)]
 for line in range(1,100):
  sr=(39 if line in (41,42) else (line-1)//2*2+1)-y
  if not 0<=sr<len(b):continue
  q=b[sr]&mask
  for j in range(8):
   if q&(1<<(j if flip else 7-j)):
    px=x+31+(scale-1)+j*scale
    for k in range(scale):
     if 0<=px+k<160:exp[78+line,px+k]=True
def choose(p):
 if v(p,'Dead')>=72:return 'result',None
 md=v(p,'MonDir');sw=v(p,'Swing')
 if sw and md&1:return 'axe',None
 i=(md>>1 if sw else md)&1
 for j in (i,i^1):
  if v(p,'HP',j):return 'monster',j
  if not sw and v(p,'Stun',j):return 'corpse',j
 return ('axe' if sw else 'empty'),None
with gzip.open(D/'native-frames.gz','rb') as f,gzip.open(D/'p1-mask.gz','rb') as g:
 assert struct.unpack('<I',f.read(4))[0]==51200
 for i in range(1,max(ids)+1):
  idx,cy,sample=struct.unpack('<QQQ',f.read(24));raw=f.read(51200);a=np.frombuffer(raw,np.uint8).reshape(320,160)
  mi=struct.unpack('<Q',g.read(8))[0];got=np.frombuffer(g.read(51200),np.uint8).reshape(320,160).astype(bool);assert idx==mi==i
  if i not in ids:continue
  p=V[i];assert p is not None,(i,'missing visible latch');q=V.get(i+1) or T[i][1]
  act,j=choose(p);c[act+'_frames']+=1;c['frames']+=1;exp=np.zeros((320,160),bool)
  if act=='monster':
   x,y=v(p,'MonsterX',j),v(p,'MonsterY',j);typ=[5,6,12,6][(v(p,'Tick')>>3)&3];fl=v(p,'ChaseDir',j)==1
   draw_p1(exp,typ,x,y,fl,255,2);c['monster_'+str(typ)+'_'+str(fl)]+=1
  elif act=='corpse':
   x,y=v(p,'MonsterX',j),v(p,'MonsterY',j);mask=60 if v(p,'Stun',j)>=9 else 24
   draw_p1(exp,5,x,y,False,mask,2);c['corpse_phase_'+str(mask)]+=1
   if 'corpse_'+str(mask) not in witness and pal is not None:
    witness['corpse_'+str(mask)]=i;Image.fromarray(pal[a[:240]]).resize((640,480),Image.Resampling.NEAREST).save(D/f'corpse-{mask}-frame{i}.png')
   if corpanchor is None:corpanchor=(x,y)
  elif act=='axe':
   aim=v(p,'SwingAim');x=v(p,'GirlX')+[8,-8,0,0,6,6,-6,-6][aim];yy=v(p,'GirlY')+[2,2,12,-8,10,-6,10,-6][aim]
   if -7<=x<=103 and -7<=yy<=99:
    y=yy if aim<4 else yy&~1 if aim&1 else yy|1
    w=min(104,x+8)-max(0,x);fl=aim in (1,6,7)
    mask=sum(1<<(j if fl else 7-j) for j in range(8) if (j>=8-w if x<0 else j<w) and 28<=31+x+j<=131)
    draw_p1(exp,[8,8,9,10,7,7,7,7][aim],x,y,fl,mask,1)
  diff=int((got!=exp).sum());outside=int(got[:78].sum()+got[178:].sum()+got[78:178,:28].sum()+got[78:178,132:].sum())
  c['p1_bad_pixels']+=diff;c['outside_p1']+=outside
  if diff or outside:
   if len(bad)<50:bad.append([i,act,'p1',diff,outside,np.argwhere(got!=exp)[:10].tolist()])
  if act!='result':
   x,y=v(p,'GirlX'),v(p,'GirlY');d=v(p,'Dead');pose=(3 if d<12 else 4) if d else (1+bool(v(p,'Tick')&8) if v(p,'Walk') else 0);fl=bool(v(p,'Facing')&8)
   want=np.zeros((100,160),bool)
   for row,z in enumerate(rom[B['Sprite'+str(pose)]:B['Sprite'+str(pose)]+12]):
    for k in range(8):
     if z&(1<<(k if fl else 7-k)):want[y+row,x+31+k]=1
   diff=int((want!=(a[78:178,:]==30)).sum());c['p0_bad_pixels']+=diff
   if diff and len(bad)<50:bad.append([i,'p0',pose,diff])
   c['girl_pose_'+str(pose)+'_'+str(fl)]+=1
   if not d and v(p,'Walk'):
    c['diagonal_walk']+=v(p,'Aim')>=4
    if 7<=x<=89 and 6<=y<=82 and pal is not None:
     crop=a[78+y-3:78+y+15,31+x-3:31+x+11].copy()
     if walk and (walk[-1][0]!=i-1 or walk[-1][2]!=fl):walk.clear()
     walk.append((i,crop,fl,pose,v(p,'Aim')))
     if len(walk)==32 and len({z[3] for z in walk})==2 and fl not in clips:clips[fl]=list(walk)
    else:walk.clear()
   else:walk.clear()
  if corpanchor is not None and pal is not None and len(corpseq)<22:
   x,y=corpanchor;cx=x+32+8;cy=y+78+8
   if 12<=cx<=148 and 12<=cy<=228:corpseq.append(a[cy-12:cy+12,cx-12:cx+12].copy())
  if kind=='natural':
   if not v(p,'Dead') and not v(q,'Dead'):
    c['active_frames']+=1;c['two_live']+=bool(v(q,'HP') and v(q,'HP',1))
    c['max_alive_seconds']=max(c['max_alive_seconds'],60*v(q,'MinBin')+v(q,'SecBin'))
    c['cuts']+=(v(q,'Cuts')-v(p,'Cuts'))&255
    c['growth']+=(v(q,'Growth')-v(p,'Growth'))&255
    c['monster_hits']+=(v(q,'MonsterHits')-v(p,'MonsterHits'))&255
    for o in (0,1):
     c['spawns']+=not v(p,'HP',o) and bool(v(q,'HP',o))
     c['kills']+=bool(v(p,'HP',o)) and not v(q,'HP',o)
     c['door_closures']+=bool(v(p,'DoorOpen',o)) and not v(q,'DoorOpen',o)
    a0={tuple(z) for z in paths[v(q,'Base')//16][:v(q,'Length')]};a1={tuple(z) for z in paths[v(q,'Base',1)//16][:v(q,'Length',1)]}
    c['overlap_frames']+=bool(a0&a1)
   if v(q,'Dead')==1 and not v(p,'Dead'):rounds.append(60*v(q,'MinBin')+v(q,'SecBin'));c['deaths']+=1
   if v(p,'Dead')>=72 and not v(q,'Dead'):c['fire_restarts']+=1
   c['new_death_sound']+=sum(reg=='AUDC0' and val==15 for reg,val,cy in A[i])
   c['mode_expert']+=bool(v(q,'RunMode')&64)
   c['mode_normal']+=not bool(v(q,'RunMode')&64)
for fl,seq in clips.items():gif([z[1] for z in seq],f'girl-{"left" if fl else "right"}-actual.gif')
gif(corpseq,'monster-death-actual.gif')
res={'counts':dict(c),'max_vblank':vbmax,'max_overscan':osmax,'survival_seconds':rounds,'witnesses':witness,'unexpected_count':len(bad),'unexpected_examples':bad[:30]}
(D/'gameplay-audit.json').write_text(json.dumps(res,indent=2));print('NATIVE_GAMEPLAY',D.name,json.dumps({k:v for k,v in res.items() if k!='unexpected_examples'}),flush=True)
assert not bad and not c['p1_bad_pixels'] and not c['p0_bad_pixels'] and not c['outside_p1'],bad[:3]
