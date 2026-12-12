"""Bounded local geometry search of two nonlethal hits during swing lock.
One monster only; ignores other actor, ranks, spawn chronology. Not cold-start evidence."""
import contextlib,io,json,itertools
from pathlib import Path
D=Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()):import geometry as g
AX=[8,-8,0,0,6,6,-6,-6];AY=[2,2,12,-8,10,-6,10,-6];KX=[10,-10,0,0,7,7,-7,-7];KY=[0,0,10,-10,7,-7,7,-7];KS=[0,1,0,2,0,2,1,3];KM=[1,1,2,2,3,3,3,3];phase=[0,1,2,1]
M={(y,p,dy):g.axe(y,p,dy) for y in range(84) for p in range(3) for dy in range(-18,8)}
B={(y,p,dy):g.body(y,p,dy) for y in range(84) for p in range(12) for dy in range(-18,12)}
def knock(gx,gy,mx,my,a):
 x=mx-gx+5;y=my-gy+2;sign=(x<0)+2*(y<0);x,y=abs(x),abs(y)
 if x+y==0 or not ((sign^KS[a])&KM[a]) and (a>=4 or a<2 and x>=y or 2<=a<4 and y>=x):k=a
 elif 2*y<=x:k=sign&1
 elif 2*x<=y:k=2+(sign>>1)
 else:k=[4,6,5,7][sign]
 return k,max(0,min(88,mx+KX[k])),max(0,min(83,my+KY[k]))
def hit(gx,gy,mx,my,a,t,ref):
 ax,ay=gx+AX[a],gy+AY[a];x=mx-ax+12;y=my-ay
 if not(-7<=ax<104 and -7<=ay<100 and 0<=x<15 and -18<=y<8):return False
 return bool(M[my,phase[(t%32)//8],y]&(1<<(14-x if ref else x)))
def safe(gx,gy,mx,my,t,face,ref):
 x=mx-gx+12;dy=my-gy
 if not(0<=x<15 and -18<=dy<12):return True
 context=4*phase[(t%32)//8]+(face^ref);return not(B[my,context,dy]&(1<<(14-x if ref else x)))
def faces(a):return [0] if a in (0,4,5) else [1] if a in (1,6,7) else [0,1]
# Wall and interior sampling, explicitly bounded. Prioritize geometry rather than searching an unbounded actual session.
coords=list(itertools.product([0,1,2,4,8,16,24,32,48,60,72,80,84,88,92,94,96],[0,1,2,4,8,16,24,32,44,60,72,80,84,86,88]));out={}
for slot,desired,gaps in [(0,6,[2,3]),(1,5,[2])]:
 examined=0;found=None
 for gx,gy in coords:
  if found:break
  for a,t,ref in itertools.product(range(8),range(0,32,2),range(2)):
   if found:break
   ax,ay=gx+AX[a],gy+AY[a]
   for mx in range(max(0,ax-12),min(88,ax+2)+1):
    if found:break
    for my in range(max(0,ay-18),min(83,ay+7)+1):
     examined+=1
     if not hit(gx,gy,mx,my,a,t,ref):continue
     k,x,y=knock(gx,gy,mx,my,a)
     if not any(safe(gx,gy,x,y,t,f,ref) for f in faces(a)):continue
     for gap,a2 in itertools.product(gaps,range(8)):
      if not hit(gx,gy,x,y,a2,t+gap,ref):continue
      k2,x2,y2=knock(gx,gy,x,y,a2)
      if k2!=desired or not any(safe(gx,gy,x2,y2,t+gap,f,ref) for f in faces(a2)):continue
      if not all(any(safe(gx,gy,x,y,u,f,ref) for f in (0,1)) for u in range(t+1,t+gap)):continue
      found=dict(girl=[gx,gy],monster=[mx,my],reflect=ref,first_aim=a,first_tick=t,gap=gap,first_knock=k,after_first=[x,y],second_aim=a2,second_knock=k2,after_second=[x2,y2]);break
     if found:break
 out[slot]=dict(examined=examined,example=found);print(slot,out[slot],flush=True)
(D/'rapid_hits.json').write_text(json.dumps(out,indent=2))
