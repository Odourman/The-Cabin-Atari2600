"""Actual F6 CPU audit, no TIA timing simulation. Real assembled instructions."""
from pathlib import Path
from py65.devices.mpu6502 import MPU
import re,json,random,collections
root=Path(__file__).resolve().parents[2]/'fullgame'
j=json.loads((root/'catalog.json').read_text());paths=[list(map(tuple,p)) for p in j['paths']]
S=[{m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(root/f'build/bank{i}.sym').read_text(),re.M)} for i in range(4)]
rom=[(root/f'build/bank{i}.bin').read_bytes() for i in range(4)]
stats=collections.Counter();rng=random.Random(20261130)
class Mem:
    def __init__(self):
        self.m=bytearray(65536);self.bank=1;self.low=256
        self.m[0x280]=255;self.m[0x282]=255;self.m[12]=128
    def __getitem__(self,a):
        if 0xfff6<=a<=0xfff9:self.bank=a-0xfff6
        if 0xf000<=a<=0xffff:return rom[self.bank][a-0xf000]
        if 0x180<=a<=0x1ff:a-=0x100
        return self.m[a]
    def __setitem__(self,a,v):
        if 0x180<=a<=0x1ff:
            a-=0x100;self.low=min(a,self.low);assert a>=S[1]['RamEnd'],hex(a)
        self.m[a]=v
    def set(self,k,v,o=0):self.m[S[1][k]+o]=v
    def get(self,k,o=0):return self.m[S[1][k]+o]
    def call(self,k,x=0,y=0,bank=1):
        self.bank=bank;a=S[bank][k]
        self.m[0x200:0x204]=bytes([0x20,a&255,a>>8,0])
        c=MPU(memory=self,pc=0x200);c.x=x;c.y=y;c.sp=255
        while c.pc!=0x203:
            c.step();assert c.processorCycles<15000,(k,hex(c.pc))
        assert c.sp==255
        return c
    def phase(self,k,bank,end,endbank):
        self.bank=bank;c=MPU(memory=self,pc=S[bank][k]);c.sp=255
        while not(self.bank==endbank and c.pc==S[endbank][end]):
            c.step();assert c.processorCycles<15000,(k,hex(c.pc))
        assert c.sp==255,(k,c.sp)
        stats['max_stack']=max(stats['max_stack'],256-self.low)
        return c.processorCycles
def setvine(m,i,p,n):
    m.set('Owner',i);m.set('Base',p*16,i);m.set('Length',n,i);m.call('SyncTip')
def path(m,i):return paths[m.get('Base',i)//16][:m.get('Length',i)]
def rect_hit(q,x,y,w,h):
    a,b=q;return x<a*4+4 and x+w>a*4 and y<b*8+8 and y+h>b*8
def overlaps(a,b,w=8,h=12):
    return a[0]<b[0]+w and a[0]+w>b[0] and a[1]<b[1]+h and a[1]+h>b[1]
def checkrect(m,x,y,w,h):
    for k,v in [('RectX',x),('RectY',y),('RectW',w-1),('RectH',h-1)]:m.set(k,v)
    c=m.call('ToRect',bank=3)
    expected=[(o,k) for o in (0,1) for k,q in enumerate(path(m,o)) if rect_hit(q,x,y,w,h)]
    assert bool(c.p&1)==bool(expected),(x,y,w,h,expected)
    if expected:assert m.get('HitOwner') in {o for o,k in expected}
    stats['rectangle_tests']+=1
    stats['max_rectangle_cycles']=max(stats['max_rectangle_cycles'],c.processorCycles)
def raster(m):
    for i in range(2):m.set('RowIdx',m.get('Base',i),i)
    m.call('PrepFirst',bank=0)
    for i in range(2):m.set('RowIdx',m.get('RowIdx',i)+1,i)
    m.set('ObjectMask',255)
    for k,a in [('GirlPtr',S[0]['Sprite0']-m.get('GirlY')),('MonsterPtr',S[0]['Sprite5']-m.get('ObjectY'))]:
        m.set(k,a&255);m.set(k,a>>8,1)
    doors=m.get('DoorOpen')+2*m.get('DoorOpen',1);m.set('WallIndex',doors*16)
    p=path(m,0)+path(m,1);c=MPU(memory=m,pc=S[0]['RowA']);c.y=0
    last=None;writes=[];lines=0;colors=[]
    def expect(row,points):
        bits=[0]*40
        for x,y in points:
            if row==y:bits[x+7]=1
        z=[]
        for off in (0,20):
            b=bits[off:off+20];z += [sum(b[i]<<(i+4) for i in range(4)),sum(b[i+4]<<(7-i) for i in range(8)),sum(b[i+12]<<i for i in range(8))]
        return z
    def check():
        nonlocal lines
        if lines%2:
            points=p
            assert [x[1] for x in writes]==expect(lines//8,points),(lines,writes,expect(lines//8,points))
            assert colors==[0xc6],(lines,colors)
        else:
            w=doors*16+lines//8
            wl=rom[0][S[0]['WallLeft']-0xf000+w];wr=rom[0][S[0]['WallRight']-0xf000+w]
            mid=rom[0][S[0]['WallRightMid']-0xf000+w]
            assert [x[1] for x in writes]==[192,wl,0,0,mid,wr],(lines,writes)
            assert colors==[0x24]
        assert [x[0] for x in writes]==[13,14,15,13,14,15],(lines,writes)
        for (_,_,t),(lo,hi) in zip(writes,[(3,21),(5,28),(5,37),(30,48),(40,53),(49,64)]):
            assert lo<=t<=hi,(lines,t,lo,hi,writes)
        lines+=1
    while c.pc!=S[0]['ToBottom']:
        pc=c.pc;op=m[pc];addr=m[pc+1] if op==0x85 else None;val=c.a
        c.step()
        if addr==2:
            if last is not None:
                stats['kernel_max_cycles']=max(stats['kernel_max_cycles'],c.processorCycles-last)
                if c.processorCycles-last>76:stats['kernel_over76']+=1
                check()
            last=c.processorCycles;writes=[];colors=[]
        elif last is not None:
            if addr in (13,14,15):writes.append((addr,val,c.processorCycles-last))
            if addr==8:colors.append(val)
        assert c.processorCycles<10000
    check();assert lines==100,lines
    stats['kernel_lines']+=lines

# Comparative 6502 logic campaign. State-guided ordinary input, no TIA/video claims.
import os,math
speed=.4
variant=os.environ['CABIN_PRESSURE']
newaim=True
def choose(m,mode):
    x,y=m.get('GirlX'),m.get('GirlY')
    mons=[(m.get('MonsterX',i),m.get('MonsterY',i),i) for i in (0,1) if m.get('HP',i)]
    vines=path(m,0)+path(m,1)
    def touching(nx,ny):return any(rect_hit(q,nx,ny,8,12) for q in vines)
    def safe(nx,ny):return 0<=nx<=96 and 0<=ny<=88 and not any(overlaps((nx,ny),(a,b)) for a,b,i in mons)
    def hit(nx,ny,ax,targets):
        rx=nx+[8,-8,0,0,6,6,-6,-6][ax];ry=ny+[2,2,12,-8,10,-6,10,-6][ax]
        return any(rx<a+w and rx+8>a and ry<b+h and ry+8>b for a,b,w,h in targets)
    def margin(nx,ny,a,b):return max(abs(nx-a)-8,abs(ny-b)-12)
    mt=[(a,b,8,12) for a,b,i in mons];vt=[(a*4,b*8,4,8) for a,b in vines]
    nearest=min(mons,key=lambda q:abs(q[0]-x)+abs(q[1]-y),default=None)
    aim=m.get('Aim');goal=(48,44)
    if nearest and mode!='defensive':
        mx,my,mi=nearest
        poses=[(mx-15,my,0),(mx+15,my,1),(mx,my-19,2),(mx,my+19,3)]
        poss=[q for q in poses if safe(q[0],q[1])]
        if poss:goal=min(poss,key=lambda q:abs(q[0]-x)+abs(q[1]-y)+sum(max(0,20-margin(q[0],q[1],a,b)) for a,b,j in mons if j!=mi)*3)[:2]
    elif not mons:
        targets=[(96*i,44) for i in (0,1) if m.get('DoorOpen',i)]
        if targets and mode!='rank':goal=min(targets,key=lambda q:abs(q[0]-x)+abs(q[1]-y))
        elif vines and mode in ('rank','skilled','careful'):
            a,b=min(vines,key=lambda q:abs(q[0]*4-x)+abs(q[1]*8-y));a*=4;b*=8
            poss=[(a-12,b),(a+7,b),(a,b-16),(a,b+10)]
            poss=[q for q in poss if safe(*q)]
            if poss:goal=min(poss,key=lambda q:abs(q[0]-x)+abs(q[1]-y))
    if nearest and mode!='defensive' and hit(x,y,aim,mt) and safe(x,y) and (not m.get('Cool') or min(margin(x,y,a,b) for a,b,i in mons)>2):return 15,0
    best=-1e9;selected=(15,0)
    for dx,dy in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
        d=(.707 if dx and dy else 1)*(speed if touching(x,y) else 1)
        nx=max(0,min(96,x+dx*4*d));ny=max(0,min(88,y+dy*4*d))
        if not safe(nx,ny) or not safe((x+nx)/2,(y+ny)/2):continue
        ax=({(1,0):0,(-1,0):1,(0,1):2,(0,-1):3,(1,1):4,(1,-1):5,(-1,1):6,(-1,-1):7}.get((dx,dy),aim) if newaim else (0 if dx>0 else 1 if dx<0 else 2 if dy>0 else 3 if dy<0 else aim))
        mh=hit(nx,ny,ax,mt);vh=hit(nx,ny,ax,vt)
        mrg=min((margin(nx,ny,a,b) for a,b,i in mons),default=100)
        score=-.6*(abs(goal[0]-nx)+abs(goal[1]-ny))
        if mons:
            if mode=='defensive':score=min(mrg,40)*2.5
            else:score+=mh*(65 if mode=='aggressive' else 45)
            if mrg<3:score-=(3-mrg)*30
            if m.get('Cool')>5 and mrg<6:score-=(6-mrg)*9
        score+=vh*(35 if mode in ('rank','skilled') else 5)
        if mode!='rank' and touching(nx,ny):score-=8
        score+=rng.random()*.02
        if score>best:
            best=score;joy=15
            if dx>0:joy&=7
            elif dx<0:joy&=11
            if dy>0:joy&=13
            elif dy<0:joy&=14
            selected=(joy,0 if mh or vh or (mons and mode!='defensive') else 128)
    return selected
results=[]
for seed in range(12):
    mode=['skilled','aggressive','defensive','rank'][seed%4]
    m=Mem();m.set('Rand',seed+1);m.phase('Game',3,'WaitOver',3)
    d=collections.Counter();last_reset=0;best=0;joy=15;fire=128
    for f in range(3600):
        oldlength=[m.get('Length',i) for i in (0,1)]
        oldgrow=m.get('Growth');oldhits=m.get('VineHits')
        m.phase('Logic',1,'AfterLogic',0)
        if not m.get('Dead'):
            d['growth_actual']+=(m.get('Growth')-oldgrow)%256
            d['rank_hits']+=(m.get('VineHits')-oldhits)%256
            for i,n in enumerate(oldlength):
                if n and not m.get('Length',i):
                    d['destroyed']+=1
                    d['destroyed_1' if n==1 else 'destroyed_2_8' if n<=8 else 'destroyed_9_20' if n<=20 else 'destroyed_21plus']+=1
        if m.get('Dead'):
            d['deaths']+=1;best=max(best,f-last_reset);last_reset=f
            m.m[0x282]=(254 if seed<8 else 190);m.m[0x280]=255;m.m[12]=128
            m.phase('Game',3,'WaitOver',3)
            continue
        if f%4==0:joy,fire=choose(m,mode)
        m.m[0x282]=255 if seed<8 else 191;m.m[0x280]=(joy<<4)|15;m.m[12]=fire
        old=[m.get('HP',i) for i in (0,1)];oldcut=m.get('Cuts');oldhits=m.get('MonsterHits');lengths=[m.get('Length',i) for i in (0,1)]
        d['active']+=1;d['monsters_'+str(sum(h>0 for h in old))]+=1
        for length in lengths:
            d['length_0' if not length else 'length_1_8' if length<=8 else 'length_9_20' if length<=20 else 'length_21plus']+=1
        d['rank_contact']+=any(rect_hit(q,m.get('GirlX'),m.get('GirlY'),8,12) for q in path(m,0)+path(m,1))
        d['growth_steps']+=int(m.get('Growth')!=locals().get('prev_growth',m.get('Growth')))
        prev_growth=m.get('Growth')
        m.phase('Game',3,'WaitOver',3)
        d['kills']+=sum(old[i]>0 and m.get('HP',i)==0 for i in (0,1))
        d['monster_hits']+=(m.get('MonsterHits')-oldhits)%256
    best=max(best,3600-last_reset)
    results.append(dict(seed=seed,mode=mode,difficulty='A' if seed<8 else 'B',longest_frames=best,**d))
print(json.dumps(dict(pressure_variant=variant,results=results),indent=2));Path('balance.json').write_text(json.dumps(dict(speed=speed,results=results),indent=2)+'\n')
