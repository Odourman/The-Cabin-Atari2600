"""Read-only state-feedback agent. No emulator state writes. Ordinary X11 inputs."""
import os,sys,time,subprocess,re,csv,json,math,random
from pathlib import Path
trace,sym,win,out=sys.argv[1:5]
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',Path(sym).read_text(),re.M)}
paths=json.loads(Path('fullgame/catalog.json').read_text())['paths']
size=json.loads(Path('fullgame/monster_size.json').read_text());H=size['height'];L,R=size['opaque_bounds']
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
# Host input only. Natural capture demonstration, then distinct policies.
# This test deliberately uses Stella's native pacing (no sleeping inside TIA).
start=time.monotonic();last_n=-1;dead_at=None;reset_hold=0;release_until=0
difficulty_stage=-1;last_choice=-1;target_idx=0
with open(out,'w',newline='') as f:
    w=csv.writer(f);w.writerow(['sec','frame','scanlines','keys','mode','x','y','hp0','hp1','vine_damage0','dead','destroyed','growth','mins','secs','vine_damage1','prevfire','difficulty'])
    try:
        while (last_n < int(os.getenv('CABIN_STOP_FRAME','0')) if os.getenv('CABIN_STOP_FRAME') else time.monotonic()-start<float(os.getenv('CABIN_SECONDS','540'))):
            st=last()
            if not st:time.sleep(.006);continue
            n,sc,r=st
            if n==last_n:time.sleep(.004);continue
            last_n=n;t=n*131/7850 if os.getenv('CABIN_STOP_FRAME') else time.monotonic()-start
            x,y=v(r,'GirlX'),v(r,'GirlY');hp=[v(r,'HP',i) for i in range(2)]
            dead=v(r,'Dead');aim=v(r,'Aim')
            age=60*v(r,'MinBin')+v(r,'SecBin')
            # Do not reset a living round at a policy transition.
            mode=['rank','beginner','offensive','defensive','door','aggressive','careful','constant','skilled'][int(t//60)%9]
            ds=int(t>=float(os.getenv('CABIN_SECONDS','540'))/2)
            if ds!=difficulty_stage:
                apply(set());subprocess.run(['xdotool','key','F5' if ds else 'F6'],check=True);difficulty_stage=ds
            if dead:
                if dead_at is None:dead_at=n
                if n-dead_at>150 and n>=reset_hold:reset_hold=n+6;release_until=n+10
                new={'F2'} if n<reset_hold else set()
            elif n<reset_hold:new={'F2'}
            elif n<release_until:new=set()
            else:
                dead_at=None
                mons=[(v(r,'MonsterX',i),v(r,'MonsterY',i),i) for i in range(2) if hp[i]]
                vines=[(a*4,b*8) for i in range(2) for a,b in paths[v(r,'Base',i)//16][:v(r,'Length',i)]]
                mt=[(a+L,b,R-L+1,H) for a,b,i in mons];vt=[(a,b,4,8) for a,b in vines]
                def safe(nx,ny):
                    return 0<=nx<=96 and 0<=ny<=88 and not any(intersects(nx,ny,8,12,a+L,b,R-L+1,H) for a,b,i in mons)
                def hit(nx,ny,ax,targets):
                    rx=nx+[8,-8,0,0,6,6,-6,-6][ax];ry=ny+[2,2,12,-8,10,-6,10,-6][ax]
                    return any(intersects(rx,ry,8,8,a,b,w,h) for a,b,w,h in targets)
                def margin(nx,ny,a,b):
                    return max(a+L-(nx+8),nx-(a+R+1),b-(ny+12),ny-(b+H))
                if mode=='beginner':
                    new=set(dirs[(n//30)%len(dirs)][2])
                    if n%60<30:new.add('space')
                else:
                    # Choose target attack poses outside contact, with horizontal
                    # and vertical approach geometry and escape space. Three
                    # distinct policy goals, plus cautious and skilled variants.
                    nearest=min(mons,key=lambda q:abs(q[0]-x)+abs(q[1]-y),default=None)
                    goal=(48,44)
                    if nearest and mode!='defensive':
                        mx,my,mi=nearest
                        candidates=[(mx+L-15,my+(H-12)//2,0),(mx+R+8,my+(H-12)//2,1),(mx,my-19,2),(mx,my+H+7,3)]
                        poss=[q for q in candidates if safe(q[0],q[1])]
                        if poss:
                            goal=min(poss,key=lambda q:abs(q[0]-x)+abs(q[1]-y)+sum(max(0,20-margin(q[0],q[1],a,b)) for a,b,j in mons if j!=mi)*3)[:2]
                    elif not mons:
                        targets=[(96*i,44) for i in (0,1) if v(r,'DoorOpen',i) and not hp[i]]
                        if targets:goal=min(targets,key=lambda q:abs(q[0]-x)+abs(q[1]-y))
                        elif mode in ('rank','careful','skilled','constant') and vines:
                            # Seek a safe attack pose next to a vine rather than
                            # walking into the solid body.
                            a,b=min(vines,key=lambda q:abs(q[0]-x)+abs(q[1]-y))
                            poss=[(a-12,b),(a+7,b),(a,b-16),(a,b+10)]
                            poss=[q for q in poss if safe(*q)]
                            if poss:goal=min(poss,key=lambda q:abs(q[0]-x)+abs(q[1]-y))
                    if nearest and hit(x,y,aim,mt) and safe(x,y) and mode!='defensive' and (not v(r,'Cool') or min(margin(x,y,a,b) for a,b,i in mons)>2):
                        new={'space'}
                    else:
                        best=-1e9;new=set()
                        for dx,dy,k in dirs:
                            d=.707 if dx and dy else 1
                            nx=max(0,min(96,x+dx*4*d));ny=max(0,min(88,y+dy*4*d))
                            if not safe(nx,ny) or not safe((x+nx)/2,(y+ny)/2):continue
                            ax={(1,0):0,(-1,0):1,(0,1):2,(0,-1):3,(1,1):4,(1,-1):5,(-1,1):6,(-1,-1):7}.get((dx,dy),aim)
                            canhit=hit(nx,ny,ax,mt);cancut=hit(nx,ny,ax,vt)
                            mrg=min((margin(nx,ny,a,b) for a,b,i in mons),default=100)
                            score=-.6*(abs(goal[0]-nx)+abs(goal[1]-ny))
                            if mons:
                                if mode=='defensive':score=min(mrg,40)*2.5
                                elif mode=='aggressive':score+=canhit*65
                                elif mode in ('offensive','door'):score+=canhit*45
                                else:score+=canhit*40
                                if mrg<3:score-=(3-mrg)*30
                                if v(r,'Cool')>5 and mrg<6:score-=(6-mrg)*9
                                if mode in ('defensive','careful','skilled') and mrg<15:score-=max(0,6-min(nx,96-nx,ny,88-ny))*3
                            score+=cancut*(35 if mode in ('rank','careful','skilled') else 5)
                            if mode!='rank' and any(intersects(nx,ny,8,12,a,b,4,8) for a,b in vines):score-=8
                            if dx or dy:score+=.1
                            score+=rng.random()*.02
                            if score>best:
                                best=score;new=set(k)
                                if hit(x,y,ax,mt) or (not mons and hit(x,y,ax,vt)) or mode=='constant':new.add('space')
                        if best==-1e9:new={'space'}
            apply(new);w.writerow([round(t,3),n,sc,'+'.join(sorted(new)),mode,x,y,*hp,v(r,'VineDamage'),dead,v(r,'Cuts'),v(r,'Growth'),v(r,'MinBin'),v(r,'SecBin'),v(r,'VineDamage',1),v(r,'PrevFire'),(v(r,'ObjectFlip')>>6)&1]);f.flush()
            time.sleep(.005)
    finally:apply(set())
