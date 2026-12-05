"""Use bounded RAM-assisted natural controller input only; explicit gate targets.
No fixture writes. Two matched seed/mode trajectories per intervention.
The split frame helper models instruction cycles, not Stella timing."""
from pathlib import Path
import json,hashlib,collections,csv,os,itertools
p=Path('development/r5/z7_phase.py').resolve();ns={'__file__':str(p)}
exec(p.read_text().split('for mode in (0,64,128,192):')[0],ns)
M,S,frame,paths=ns['Mem'],ns['S'],ns['frame'],ns['paths']
assert hashlib.sha256(b''.join(ns['rom'])).hexdigest()=='e2d4a7de308a8dd18d84c30acbe95e93820352a66c2ff5dcfd9351ec1a68a796'
class Bus(M):
 def __init__(self):super().__init__();self.fire=128
 def __getitem__(self,a):return self.fire if a==12 else super().__getitem__(a)
 def __setitem__(self,a,v):
  if a!=12:super().__setitem__(a,v)
D=[(7,1,0),(11,-1,0),(13,0,1),(14,0,-1),(5,1,1),(6,1,-1),(9,-1,1),(10,-1,-1)]
AX=[8,-8,0,0,6,6,-6,-6];AY=[2,2,12,-8,10,-6,10,-6]
def rect(x,y,w,h,a,b,c,d):return x<a+c and x+w>a and y<b+d and y+h>b
def action(m,family,arm,n):
 x,y=m.get('GirlX'),m.get('GirlY')
 if m.get('Dead'):return 15,m.get('Dead')>=72 and n%2==0,'restart'
 if m.get('Swing') or m.get('PrevFire'):return 15,False,'release'
 if family=='door':
  opened=[i for i in (0,1) if m.get('DoorOpen',i)]
  if not opened:return 15,False,'wait'
  i=min(opened,key=lambda i:abs(x-96*i));tx,ty=(96*i if arm else (14 if i==0 else 82)),44
  if abs(x-tx)<=1 and abs(y-ty)<=1:return 15,False,'near'
  j,dx,dy=min(D,key=lambda z:abs(max(0,min(96,x+2*z[1]))-tx)+abs(max(0,min(88,y+2*z[2]))-ty))
  return j,False,'door-approach'
 targets=[(a*4,b*8,4,8,i) for i in (0,1) for a,b in paths[m.get('Base',i)//16][:m.get('Length',i)]]
 if not targets:return 15,False,'wait-growth'
 # Explicitly navigate toward a legal axe position; do not score distant
 # unreachable hits as if they were actual attacks.
 aim=[(i,j) for i,(j,_,_) in enumerate(D) if any(rect(x+AX[i],y+AY[i],8,8,*t[:4]) for t in targets)]
 if aim:
  i,j=aim[0]
  if m.get('Aim')!=i:return j,False,'aim'
  return j,bool(arm),'rank-attempt' if arm else 'rank-withhold'
 opts=[]
 for a,b,w,h,o in targets:
  for i,(j,dx,dy) in enumerate(D):
   tx=max(0,min(96,a-AX[i]));ty=max(0,min(88,b-AY[i]))
   if rect(tx+AX[i],ty+AY[i],8,8,a,b,w,h):opts.append((abs(x-tx)+abs(y-ty),tx,ty))
 if not opts:return 15,False,'no-target'
 _,tx,ty=min(opts)
 j,dx,dy=min(D,key=lambda z:abs(max(0,min(96,x+2*z[1]))-tx)+abs(max(0,min(88,y+2*z[2]))-ty))
 return j,False,'rank-approach'
E=Path('evidence/tilt');E.mkdir(parents=True,exist_ok=True);results=[]
for family,mode,seed,arm in itertools.product(('door','vine'),(0,64),(17,43),(0,1)):
 m=Bus();m.m[0x282]=191|mode;m.m[0x284]=seed;m.phase('Game',3,'WaitOver',3);m.set('Rand',seed);c=collections.Counter();errors=[];first=[]
 with (E/f'{family}-{mode}-{seed}-{arm}.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['frame','j','s','f','intent','vb','os','before','after'])
  for n in range(1200):
   j,fire,intent=action(m,family,arm,n);m.m[0x280]=(j<<4)|15;m.m[0x282]=191|mode;m.fire=0 if fire else 128
   before=bytes(m.m[128:256]);old=[m.get(k,i) for k in ('DoorOpen','HP','Length','VineDamage') for i in (0,1)];d=m.get('Dead');cuts=m.get('Cuts');growth=m.get('Growth')
   try:vb,os=frame(m)
   except Exception as e:errors.append(dict(frame=n,error=repr(e),ram=before.hex()));break
   new=[m.get(k,i) for k in ('DoorOpen','HP','Length','VineDamage') for i in (0,1)]
   w.writerow([n,j,191|mode,m.fire,intent,vb,os,before.hex(),bytes(m.m[128:256]).hex()])
   c['frames']+=1;c[intent]+=1;c['max_os']=max(c['max_os'],os);c['max_vb']=max(c['max_vb'],vb)
   if not d:
    c['active']+=1;c['deaths']+=bool(m.get('Dead'))
    c['max_alive']=max(c['max_alive'],60*m.get('MinBin')+m.get('SecBin'))
    c['closures']+=sum(bool(a and not b) for a,b in zip(old[:2],new[:2]))
    c['cuts']+=(m.get('Cuts')-cuts)&255;c['growth']+=(m.get('Growth')-growth)&255
    if old[:2]!=new[:2] or old[4:8]!=new[4:8]:
     if len(first)<40:first.append(dict(n=n,intent=intent,before=before.hex(),after=bytes(m.m[128:256]).hex()))
   if vb>2600 or os>2150:errors.append(dict(frame=n,vb=vb,os=os,ram=before.hex(),input=[j,191|mode,m.fire]));break
 z=dict(family=family,mode=mode,seed=seed,arm=arm,counts=dict(c),errors=errors,witnesses=first)
 results.append(z);(E/'summary.json').write_text(json.dumps(results,indent=2));print('TILT2',json.dumps({k:v for k,v in z.items() if k!='witnesses'}),flush=True)
 if errors:raise AssertionError(errors)
