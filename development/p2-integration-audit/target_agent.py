"""Read-only state-feedback agent. No emulator state writes. Ordinary X11 inputs."""
import os,sys,time,subprocess,re,csv,json,math,random
from pathlib import Path
trace,sym,win,out=sys.argv[1:5]
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',Path(sym).read_text(),re.M)}
paths=json.loads(Path('fullgame/catalog.json').read_text())['paths']
keys=set();rng=random.Random(20261130)
def apply(new):
    global keys
    for k in sorted(keys-new):subprocess.run(['xdotool','keyup',k],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for k in sorted(new-keys):subprocess.run(['xdotool','keydown',k],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    keys=new
def v(r,k,i=0):return r[S[k]+i]
def last():
    try:
        with open(trace,'rb') as f:
            f.seek(0,2);f.seek(max(0,f.tell()-65536));d=f.read()
        l=[l for l in d.splitlines() if l.startswith(b'CABIN_FRAME,') and len(l.split(b',')[-1])==256][-1]
        n,sc,h=l.split(b',')[1:]
        return int(n),int(sc),bytes.fromhex(h.decode())
    except (OSError,ValueError,IndexError):return None
def intersects(x,y,w,h,a,b,c,d):return x<a+c and x+w>a and y<b+d and y+h>b
dirs=[(0,0,set()),(1,0,{'Right'}),(-1,0,{'Left'}),(0,1,{'Down'}),(0,-1,{'Up'}),(1,1,{'Right','Down'}),(1,-1,{'Right','Up'}),(-1,1,{'Left','Down'}),(-1,-1,{'Left','Up'})]
waypoints=[(12,20),(84,20),(84,68),(12,68),(48,44)]
subprocess.run(['xdotool','windowfocus',win],check=False)
# Stationary ambush first, then clear nearby rank roots. Ordinary X11 input.
start=time.monotonic();last_n=-1;dead_at=None;reset_until=0;release_until=0;hold_until=0
with open(out,'w',newline='') as f:
    w=csv.writer(f);w.writerow(['sec','frame','scanlines','keys','mode','x','y','hp0','hp1','captured','dead','cuts','growth','mins','secs'])
    try:
        while time.monotonic()-start<float(os.getenv('CABIN_SECONDS','150')):
            st=last()
            if not st:time.sleep(.02);continue
            n,sc,r=st
            if n==last_n:time.sleep(.012);continue
            last_n=n;t=time.monotonic()-start
            x,y=v(r,'GirlX'),v(r,'GirlY');hp=[v(r,'HP',i) for i in range(2)]
            dead=v(r,'Dead');capt=v(r,'Captured');aim=v(r,'Aim')
            mode=int(t//50)%3
            if dead:
                if dead_at is None:dead_at=n
                if n-dead_at>22 and n>=reset_until:reset_until=n+16;release_until=n+24
                new={'F2'} if n<reset_until else set()
            elif n<reset_until:new={'F2'}
            elif n<release_until:new=set()
            elif capt:
                dead_at=None
                # Wait for confirmed FIRE release, then confirmed new edge.
                if v(r,'PrevFire'):new=set()
                else:new={'space'}
            else:
                dead_at=None
                mons=[(v(r,'MonsterX',i),v(r,'MonsterY',i)) for i in range(2) if hp[i]]
                vines=[(a*4,b*8) for i in range(2) for a,b in paths[v(r,'Base',i)//16][:v(r,'Length',i)]]
                def safe(nx,ny):
                    return 0<=nx<=96 and 0<=ny<=88 and not any(intersects(nx,ny,8,12,a,b,4,8) for a,b in vines) and not any(intersects(nx,ny,8,12,a,b,8,12) for a,b in mons)
                def hit(nx,ny,ax,targets):
                    rx=max(0,nx+[8,-8,0,0][ax]);ry=max(0,ny+[2,2,12,-8][ax])
                    return any(intersects(rx,ry,8,8,a,b,w,h) for a,b,w,h in targets)
                mt=[(a,b,8,12) for a,b in mons];vt=[(a,b,4,8) for a,b in vines]
                if hit(x,y,aim,mt) and safe(x,y):
                    # stop and wait for the 16-frame cooldown; fresh edge if needed
                    new={'space'}
                elif not mons and mode==1 and vines:
                    target=min(vines,key=lambda q:abs(q[0]-x)+abs(q[1]-y))
                    if hit(x,y,aim,vt):new={'space'}
                    else:
                        best=-1e9;new=set()
                        for dx,dy,k in dirs[1:5]:
                            nx=x+dx*3;ny=y+dy*3;ax=0 if dx>0 else 1 if dx<0 else 2 if dy>0 else 3
                            if not safe(nx,ny):continue
                            score=-abs(target[0]-nx)-abs(target[1]-ny)+50*hit(nx,ny,ax,vt)
                            if score>best:best=score;new=set(k)|{'space'}
                elif mons:
                    mx,my=min(mons,key=lambda q:abs(q[0]-x)+abs(q[1]-y))
                    dx=mx-x;dy=my-y
                    ax=(0 if dx>0 else 1) if abs(dx)>=abs(dy) else (2 if dy>0 else 3)
                    key=['Right','Left','Down','Up'][ax]
                    # Stay still if the monster is approaching and our last aim faces it.
                    if ax==aim and (abs(dx)>16 or abs(dy)>14) and len(mons)==1 and safe(x,y):
                        new={'space'}
                    else:
                        best=-1e9;new={'space'}
                        for ddx,ddy,k in dirs:
                            nx=x+ddx*3;ny=y+ddy*3
                            if not safe(nx,ny):continue
                            aa=0 if ddx>0 else 1 if ddx<0 else 2 if ddy>0 else 3 if ddy<0 else aim
                            dist=min(abs(a-nx)+abs(b-ny) for a,b in mons)
                            score=-abs(dist-16)*2+60*hit(nx,ny,aa,mt)+10*(aa==ax)
                            if dist<11:score-=70
                            if score>best:best=score;new=set(k)|{'space'}
                else:
                    # Wait near room center; choose approach from actual spawn.
                    new={'space'} if mode!=2 else set()
            apply(new);w.writerow([round(t,3),n,sc,'+'.join(sorted(new)),mode,x,y,*hp,capt,dead,v(r,'Cuts'),v(r,'Growth'),v(r,'MinBin'),v(r,'SecBin')]);f.flush()
            time.sleep(.025)
    finally:apply(set())
