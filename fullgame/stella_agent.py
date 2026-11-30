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
waypoints=[(5,8),(89,8),(89,82),(5,82),(48,44)]
subprocess.run(['xdotool','windowfocus',win],check=False)
start=time.monotonic();dead_since=None;reset_hold=-1;release_until=-1;fire_at=-1;released_at=0;way=0;last_mode=-1;last_n=-1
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
                    if n-fire_at>=9:new=set();released_at=n
                    else:new={'space'}
                elif n-released_at>=5:new={'space'};fire_at=n
                else:new=set()
            else:
                dead_since=None
                mons=[(v(r,'MonsterX',i),v(r,'MonsterY',i)) for i in range(2) if hp[i]]
                vines=[(a*4,b*8) for i in range(2) for a,b in paths[v(r,'Base',i)//16][:v(r,'Length',i)]]
                if abs(waypoints[way][0]-x)+abs(waypoints[way][1]-y)<9:way=(way+1)%len(waypoints)
                tx,ty=waypoints[way]
                nearest=min(mons,key=lambda m:math.hypot(m[0]-x,m[1]-y),default=None)
                best=-1e9;new=set()
                for dx,dy,k in dirs:
                    d=.707 if dx and dy else 1
                    nx=max(0,min(96,x+dx*4*d));ny=max(0,min(88,y+dy*4*d))
                    if any(intersects(nx,ny,8,12,a,b,4,8) for a,b in vines):continue
                    if any(intersects(nx,ny,8,12,a,b,8,12) for a,b in mons):continue
                    score=0
                    if mons:
                        dist=min(math.hypot(a-nx,b-ny) for a,b in mons)
                        score+=min(dist,38)*(1.3 if mode==0 else .9)
                        if dist<17:score-=(17-dist)*6
                    score-=.25*(abs(tx-nx)+abs(ty-ny))
                    if dx or dy:score+=1
                    # Attack when safe and oriented toward a target, avoid running into body.
                    ax=0 if dx>0 else 1 if dx<0 else 2 if dy>0 else 3 if dy<0 else v(r,'Aim')
                    axx=nx+[8,-8,0,0][ax];ayy=ny+[2,2,12,-8][ax]
                    hit=any(intersects(axx,ayy,8,8,a,b,8,12) for a,b in mons)
                    cut=any(intersects(axx,ayy,8,8,a,b,4,8) for a,b in vines)
                    if hit and v(r,'Cool')<=4:score+=18 if mode!=0 else 11
                    if cut and mode==2:score+=15
                    score+=rng.random()*.3
                    if score>best:
                        best=score;new=set(k)
                        if hit or cut or (mode!=0 and n%17<12):new.add('space')
                if best==-1e9:new={'space'}
            apply(new);w.writerow([round(t,3),n,sc,'+'.join(sorted(new)),mode,x,y,*hp,capt,dead,v(r,'Cuts'),v(r,'Growth'),v(r,'MinBin'),v(r,'SecBin')]);f.flush()
            time.sleep(.025)
    finally:apply(set())
