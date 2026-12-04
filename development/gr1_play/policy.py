"""Shared policy for CPU and Stella. Observations read only. FIRE locks movement."""
import random
DIRS=[(0,0,15),(1,0,7),(-1,0,11),(0,1,13),(0,-1,14),(1,1,5),(1,-1,6),(-1,1,9),(-1,-1,10)]
AIM={7:0,11:1,13:2,14:3,5:4,6:5,9:6,10:7}
AX=[8,-8,0,0,6,6,-6,-6]; AY=[2,2,12,-8,10,-6,10,-6]
def overlap(x,y,w,h,a,b,c,d):
    return x<a+c and x+w>a and y<b+d and y+h>b
def choose(v,paths,profile,n,rng):
    x,y=v('GirlX'),v('GirlY')
    monsters=[(v('MonsterX',i),v('MonsterY',i),i) for i in range(2) if v('HP',i)]
    vines=[(a*4,b*8) for i in range(2) for a,b in paths[v('Base',i)//16][:v('Length',i)]]
    open_doors=[i for i in range(2) if v('DoorOpen',i)]
    def margin(nx,ny):return min((max(max(a+5-(nx+8),nx-(a+13)),max(b-(ny+12),ny-(b+16))) for a,b,i in monsters),default=100)
    def hit(aim,kind):
        rx,ry=x+AX[aim],y+AY[aim]
        return any(overlap(rx,ry,8,8,a,b,w,h) for a,b,w,h in kind)
    mt=[(a+5,b,8,16) for a,b,i in monsters];vt=[(a,b,4,8) for a,b in vines]
    # Door pair: same attack/movement policy and same RNG; only close goal/avoidance differs.
    paired=profile in ('door','open')
    target=(48,44)
    if open_doors and profile=='door':
        target=(96*min(open_doors,key=lambda i:abs(x-96*i)),44)
    elif monsters and profile!='evasion':
        a,b,i=min(monsters,key=lambda z:abs(z[0]-x)+abs(z[1]-y))
        opts=[(a-11,b),(a+16,b),(a+5,b-19),(a+5,b+20)]
        opts=[(a,b) for a,b in opts if 0<=a<=96 and 0<=b<=88 and margin(a,b)>=0]
        if opts:target=min(opts,key=lambda z:abs(z[0]-x)+abs(z[1]-y))
    elif vines and profile in ('balanced','vine','door','open'):
        a,b=min(vines,key=lambda z:abs(z[0]-x)+abs(z[1]-y))
        opts=[(a-12,b),(a+7,b),(a,b-16),(a,b+10)]
        opts=[(a,b) for a,b in opts if 0<=a<=96 and 0<=b<=88]
        if opts:target=min(opts,key=lambda z:abs(z[0]-x)+abs(z[1]-y))
    if profile=='adversarial':
        return rng.choice([7,11,13,14,5,6,9,10,15]), (n%112<56 if n%336<224 else rng.randrange(2)==0)
    if profile=='adaptive':
        if monsters:
            a,b,i=min(monsters,key=lambda z:abs(z[0]+5-x)+abs(z[1]-y))
            opts=[(a-8,b+2),(a+13,b+2),(a+4,b-15),(a+4,b+15)]
            opts=[(u,w) for u,w in opts if 7<=u<=89 and 0<=w<=88 and margin(u,w)>=2]
            if opts:target=min(opts,key=lambda z:abs(z[0]-x)+abs(z[1]-y))
        else:
            target=(48,44)
    # Aiming is permitted during FIRE lock. Strike from current safe pose,
    # then release and reposition instead of holding FIRE while trying to walk.
    if profile!='evasion' and v('Cool')<=1 and not v('Swing') and margin(x,y)>=1:
        aims=[(a,j) for j,a in AIM.items() if hit(a,mt)]
        if aims:return aims[0][1],True
        if not monsters and profile in ('vine','balanced','door'):
            aims=[(a,j) for j,a in AIM.items() if hit(a,vt)]
            if aims:return aims[0][1],True
    best=(-1e12,15,False)
    for dx,dy,j in DIRS:
        nx=max(0,min(96,x+dx*3));ny=max(0,min(88,y+dy*3))
        m=margin(nx,ny);aim=AIM.get(j,v('Aim'))
        mh=hit(aim,mt);vh=hit(aim,vt)
        # No-close policy avoids contact zone with a safety buffer; unintended closures counted.
        if profile in ('open','adaptive') and 27<=ny<=60 and min(nx,96-nx)<13:continue
        score=-.6*(abs(nx-target[0])+abs(ny-target[1]))
        if profile=='evasion':score=min(m,50)*3 - max(0,10-min(nx,96-nx,ny,88-ny))*2
        else:
            score+=mh*(65 if profile in ('combat','adaptive') else 42)
            score+=vh*(35 if profile=='vine' else 12)
            if profile=='door' and open_doors:score-=.8*(abs(nx-target[0])+abs(ny-target[1]))
        if m<5:score-=(5-m)*45
        if profile=='adaptive' and m<7:score-=(7-m)*12
        if any(overlap(nx,ny,8,12,a,b,4,8) for a,b in vines):score-=4
        if dx or dy:score+=.1
        score+=rng.random()*.01
        fire=profile!='evasion' and (mh or (vh and (not monsters or profile=='vine'))) and not v('Cool') and margin(x,y)>=1
        if score>best[0]:best=(score,j,fire)
    return best[1],best[2]
