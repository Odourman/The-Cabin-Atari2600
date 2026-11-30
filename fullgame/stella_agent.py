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
start=time.monotonic();dead_since=None;reset_hold=-1;release_until=-1;fire_at=-1;released_at=0;way=0;last_mode=-1;last_n=-1;last_choice=-100;held_choice=set()
with open(out,'w',newline='') as f:
    w=csv.writer(f);w.writerow(['sec','frame','scanlines','keys','mode','x','y','hp0','hp1','captured','dead','cuts','growth','mins','secs'])
    try:
        while time.monotonic()-start<float(os.getenv('CABIN_SECONDS','60')):
            st=last()
            if not st:time.sleep(.025);continue
            n,sc,r=st
            if n==last_n:time.sleep(.012);continue
            last_n=n;t=time.monotonic()-start
            dead=v(r,'Dead');capt=v(r,'Captured');x=v(r,'GirlX');y=v(r,'GirlY');hp=[v(r,'HP',i) for i in range(2)]
            mode=int(t//25)%3
            if dead:
                if dead_since is None:dead_since=n
                if n-dead_since>=26 and n>=release_until:
                    if reset_hold<0:reset_hold=n+18
                    if n<reset_hold:new={'F2'}
                    else:new=set();reset_hold=-1;release_until=n+12
                else:new=set()
            elif reset_hold>=0:
                if n<reset_hold:new={'F2'}
                else:new=set();reset_hold=-1;release_until=n+12;dead_since=None
            elif n<release_until:new=set()
            elif capt:
                dead_since=None
                if 'space' in keys:
                    if n-fire_at>=24:new=set();released_at=n
                    else:new={'space'}
                elif n-released_at>=20:new={'space'};fire_at=n
                else:new=set()
            else:
                dead_since=None
                mons=[(v(r,'MonsterX',i),v(r,'MonsterY',i)) for i in range(2) if hp[i]]
                vines=[(a*4,b*8) for i in range(2) for a,b in paths[v(r,'Base',i)//16][:v(r,'Length',i)]]
                if abs(waypoints[way][0]-x)+abs(waypoints[way][1]-y)<9:way=(way+1)%len(waypoints)
                tx,ty=waypoints[way]
                nearest=min(mons,key=lambda m:math.hypot(m[0]-x,m[1]-y),default=None)
                # If the nearest monster is in a safe axe zone, face it,
                # then stand and autoattack. Avoid the body even during a swing.
                def axe_hit(nx,ny,a):
                    axx=nx+[8,-8,0,0][a];ayy=ny+[2,2,12,-8][a]
                    return any(intersects(axx,ayy,8,8,a0,b0,8,12) for a0,b0 in mons)
                def safe_pos(nx,ny):
                    return (0<=nx<=96 and 0<=ny<=88 and
                        not any(intersects(nx,ny,8,12,a,b,4,8) for a,b in vines) and
                        not any(intersects(nx,ny,8,12,a,b,8,12) for a,b in mons))
                if nearest and axe_hit(x,y,v(r,'Aim')) and safe_pos(x,y) and mode!=0:
                    new={'space'}
                elif n-last_choice<7 and held_choice:
                    new=held_choice.copy()
                else:
                    best=-1e9;new=set()
                    for dx,dy,k in dirs:
                        d=.707 if dx and dy else 1
                        nx=max(0,min(96,x+dx*8*d));ny=max(0,min(88,y+dy*8*d))
                        midx=(nx+x)/2;midy=(ny+y)/2
                        if not safe_pos(nx,ny) or not safe_pos(midx,midy):continue
                        # Penalize proximity to both root corridors, avoid corners.
                        score=-.15*(abs(tx-nx)+abs(ty-ny))
                        score-=max(0,16-nx)*.22+max(0,nx-80)*.22+max(0,12-ny)*.55+max(0,ny-76)*.55
                        if abs(nx-52)<15 and (ny<19 or ny>69):score-=15
                        if mons:
                            dist=min(math.hypot(a-nx,b-ny) for a,b in mons)
                            score+=min(dist,30)*(1.1 if mode==0 else .7)
                            if dist<14:score-=(14-dist)*9
                            # Prefer space for the next retreat, not a dead end.
                            if min(nx,96-nx,ny,88-ny)<5 and dist<28:score-=16
                        ax=0 if dx>0 else 1 if dx<0 else 2 if dy>0 else 3 if dy<0 else v(r,'Aim')
                        axx=nx+[8,-8,0,0][ax];ayy=ny+[2,2,12,-8][ax]
                        hit=axe_hit(nx,ny,ax)
                        cut=any(intersects(axx,ayy,8,8,a,b,4,8) for a,b in vines)
                        if hit and mode!=0:score+=30
                        if cut and mode==2:score+=19
                        if dx or dy:score+=1
                        score+=rng.random()*.1
                        if score>best:
                            best=score;new=set(k)
                            if hit or cut or mode!=0:new.add('space')
                    if best==-1e9:
                        # Attempt a clean single-axis escape; do not keep
                        # walking into a wall or body when no projected path.
                        best=-1e9
                        for dx,dy,k in dirs[1:5]:
                            nx=x+dx;ny=y+dy
                            if not safe_pos(nx,ny):continue
                            score=min((math.hypot(a-nx,b-ny) for a,b in mons),default=100)
                            if score>best:best=score;new=set(k)|{'space'}
                        if best==-1e9:new={'space'}
                    held_choice=new.copy();last_choice=n
            apply(new);w.writerow([round(t,3),n,sc,'+'.join(sorted(new)),mode,x,y,*hp,capt,dead,v(r,'Cuts'),v(r,'Growth'),v(r,'MinBin'),v(r,'SecBin')]);f.flush()
            time.sleep(.025)
    finally:apply(set())
