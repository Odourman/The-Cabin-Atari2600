"""Read-only state-feedback agent. No emulator state writes. Ordinary X11 inputs."""
import os,sys,time,subprocess,re,csv,json,math,random
from pathlib import Path
trace,sym,win,out=sys.argv[1:5]
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',Path(sym).read_text(),re.M)}
paths=json.loads(Path('fullgame/catalog.json').read_text())['paths']
keys=set();rng=random.Random(20261130)
def apply(new):
    global keys
    cmd=['xdotool']
    if keys-new:cmd+=['keyup','--delay','0']+sorted(keys-new)
    if new-keys:cmd+=['keydown','--delay','0']+sorted(new-keys)
    if len(cmd)>1:subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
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
# Ordinary input only. Capture diagnostic uses natural movement to window root.
start=time.monotonic();last_n=-1;dead_at=None;reset_until=0;release_until=0
difficulty_stage=-1
with open(out,'w',newline='') as f:
    w=csv.writer(f);w.writerow(['sec','frame','scanlines','keys','mode','x','y','hp0','hp1','vine_damage0','dead','destroyed','growth','mins','secs','vine_damage1','prevfire','difficulty'])
    try:
        while time.monotonic()-start<float(os.getenv('CABIN_SECONDS','480')):
            st=last()
            if not st:time.sleep(.012);continue
            n,sc,r=st
            if n==last_n:time.sleep(.005);continue
            last_n=n;t=time.monotonic()-start
            x,y=v(r,'GirlX'),v(r,'GirlY');hp=[v(r,'HP',i) for i in range(2)]
            dead=v(r,'Dead');aim=v(r,'Aim')
            ds=int(t>=float(os.getenv('CABIN_SECONDS','480'))/2)
            if ds!=difficulty_stage:
                apply(set());subprocess.run(['xdotool','key','F5' if ds else 'F6'],check=True);difficulty_stage=ds
            tick=v(r,'Tick');age=60*v(r,'MinBin')+v(r,'SecBin')
            mode=['rank','beginner','offensive','defensive','door','aggressive','careful','constant','skilled'][int(t//60)%9]
            if dead:
                if dead_at is None:dead_at=n
                if n-dead_at>20 and n>=reset_until:reset_until=n+12;release_until=n+18
                new={'F2'} if n<reset_until else set()
            elif n<reset_until:new={'F2'}
            elif n<release_until:new=set()
            else:
                dead_at=None
                mons=[(v(r,'MonsterX',i),v(r,'MonsterY',i)) for i in range(2) if hp[i]]
                vines=[(a*4,b*8) for i in range(2) for a,b in paths[v(r,'Base',i)//16][:v(r,'Length',i)]]
                mt=[(a,b,8,12) for a,b in mons];vt=[(a,b,4,8) for a,b in vines]
                def safe(nx,ny):
                    return 0<=nx<=96 and 0<=ny<=88 and not any(intersects(nx,ny,8,12,a,b,8,12) for a,b in mons)
                def hit(nx,ny,ax,targets):
                    rx=nx+[8,-8,0,0][ax];ry=ny+[2,2,12,-8][ax]
                    return any(intersects(rx,ry,8,8,a,b,w,h) for a,b,w,h in targets)
                if mode=='beginner':
                    new=set(dirs[(n//30)%len(dirs)][2])
                    if n%60<30:new.add('space')
                elif mons and hit(x,y,aim,mt) and safe(x,y) and mode!='defensive':
                    # Use first edge when available; sustain normal autoattack.
                    new={'space'}
                else:
                    best=-1e9;new=set()
                    for dx,dy,k in dirs:
                        d=.707 if dx and dy else 1
                        nx=max(0,min(96,x+dx*3*d));ny=max(0,min(88,y+dy*3*d))
                        if not safe(nx,ny):continue
                        ax=0 if dx>0 else 1 if dx<0 else 2 if dy>0 else 3 if dy<0 else aim
                        dist=min((abs(a-nx)+abs(b-ny) for a,b in mons),default=100)
                        canhit=hit(nx,ny,ax,mt);cancut=hit(nx,ny,ax,vt)
                        score=0
                        if mons:
                            if mode=='defensive':score+=min(dist,45)*1.5
                            elif mode=='aggressive':score-=abs(dist-14)*2
                            else:score-=abs(dist-17)*1.4
                            if dist<12:score-=(12-dist)*10
                            score+=canhit*(48 if mode=='aggressive' else 35 if mode!='defensive' else 8)
                            if mode in ('door','skilled') and not(dx or dy) and ax==aim:score+=3
                        else:
                            # Close open doors when no associated live monster; otherwise
                            # clear accessible vines or wait for the next arrival.
                            targets=[(96*i,44) for i in (0,1) if v(r,'DoorOpen',i) and not hp[i]]
                            if targets:
                                score-=.8*min(abs(a-nx)+abs(b-ny) for a,b in targets)
                            elif vines and mode in ('rank','careful','skilled','constant'):
                                score-=.18*min(abs(a-nx)+abs(b-ny) for a,b in vines)
                            else:score-=.15*(abs(nx-48)+abs(ny-44))
                        score+=cancut*(30 if mode in ('rank','careful','skilled') else 5)
                        if mode!='rank' and any(intersects(nx,ny,8,12,a,b,4,8) for a,b in vines):score-=8
                        if mode!='defensive' and mons and min(nx,96-nx,ny,88-ny)<4:score-=5
                        score+=rng.random()*.05
                        if score>best:
                            best=score;new=set(k)
                            if canhit or cancut or mode=='constant' or (mons and mode!='defensive'):new.add('space')
                    if best==-1e9:new={'space'}
            apply(new);w.writerow([round(t,3),n,sc,'+'.join(sorted(new)),mode,x,y,*hp,v(r,'VineDamage'),dead,v(r,'Cuts'),v(r,'Growth'),v(r,'MinBin'),v(r,'SecBin'),v(r,'VineDamage',1),v(r,'PrevFire'),(v(r,'ObjectFlip')>>6)&1]);f.flush()
            time.sleep(.007)
    finally:apply(set())
