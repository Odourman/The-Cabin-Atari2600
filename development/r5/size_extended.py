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

# Actual ROM fixtures, deliberately not represented as emulator play.
class AudioMem(Mem):
    def __init__(self):
        super().__init__();self.audio=[]
    def __setitem__(self,a,v):
        if a in (0x15,0x16,0x17,0x18,0x19,0x1a):self.audio.append((a,v))
        super().__setitem__(a,v)
def init():
    m=AudioMem();m.phase('Game',3,'WaitOver',3);m.audio.clear();return m
def fire(m):
    m.m[12]=0;m.call('Fire',bank=3)
def commit_hit(m):
    m.phase('Logic',1,'AfterLogic',0)
def sound(m,hit):
    assert (len(m.audio)>0)==hit,m.audio
    if hit:assert m.audio==[(0x15,8),(0x17,2)],m.audio
for i,p in enumerate(paths):
    o=i//8
    for n,damage in [(8,1),(20,2)]:
        m=init();setvine(m,o,i,n);setvine(m,o^1,(o^1)*8,0)
        m.set('VineDamage',damage,o);m.set('Owner',o)
        m.call('Grow')
        assert len(path(m,o))==n+1 and m.get('VineDamage',o)==damage
        m.set('HitOwner',o);m.set('SkipGrow',1);commit_hit(m)
        assert m.get('VineDamage',o)==damage+1 and len(path(m,o))==n+1
        m.set('SkipGrow',1);commit_hit(m)
        assert len(path(m,o))==0 and m.get('VineDamage',o)==0
        stats['growth_class_persistence_cases']+=1
# Exact two-owner destruction, recovery timer and regrowth.
for i in range(8):
    for k in range(8,16):
        for o in (0,1):
            m=init();setvine(m,0,i,1);setvine(m,1,k,1)
            other=path(m,o^1);oldbase=m.get('Base',o)
            m.set('VineDamage',1,o);m.set('VineDamage',1,o^1)
            m.set('Timer',200,o^1);m.set('HitOwner',o);m.set('SkipGrow',1)
            commit_hit(m)
            assert not path(m,o) and path(m,o^1)==other
            assert m.get('VineDamage',o^1)==1 and m.get('Timer',o^1)==200
            assert m.get('Base',o)!=oldbase
            for n in range(47):
                m.set('Tick',(n+o+1)&255);commit_hit(m)
                assert not path(m,o)
            m.set('Tick',o);commit_hit(m)
            assert len(path(m,o))==1 and not m.get('VineDamage',o)
            assert path(m,o^1)==other and m.get('Timer',o^1)==176
            stats['independent_regrowth_cases']+=1
# Full fixed-point swept contact oracle, includes borders, both ranks, diagonal and fractions.
for n in range(4096):
    i=rng.randrange(8);k=rng.randrange(8,16)
    a=rng.randrange(len(paths[i])+1);b=rng.randrange(j['thresholds'][i*8+k-8][a]+1)
    m=init();setvine(m,0,i,a);setvine(m,1,k,b)
    x=rng.randrange(97);y=rng.randrange(89);fx=rng.randrange(256);fy=rng.randrange(256)
    joy=rng.randrange(16)
    dx=int(not joy&8)-int(not joy&4);dy=int(not joy&2)-int(not joy&1)
    rx=x-int(dx<0 and x>0);ry=y-int(dy<0 and y>0)
    rw=8+int(dx>0 or (dx<0 and x>0));rh=12+int(dy>0 or (dy<0 and y>0))
    contact=any(rect_hit(q,rx,ry,rw,rh) for q in path(m,0)+path(m,1))
    v=(72 if dx and dy else 102) if contact else (181 if dx and dy else 256)
    tx=fx+dx*v;ty=fy+dy*v
    nx=x+tx//256;ny=y+ty//256
    if not 0<=nx<=96:nx=x
    if not 0<=ny<=88:ny=y
    m.set('GirlX',x);m.set('GirlY',y);m.set('XFrac',fx);m.set('YFrac',fy);m.m[0x280]=(joy<<4)|15
    m.call('MoveGirl',bank=3)
    assert (m.get('GirlX'),m.get('GirlY'),m.get('XFrac'),m.get('YFrac'))==(nx,ny,tx%256,ty%256),(n,joy,contact,x,y,nx,ny)
    stats['swept_contact_cases']+=1;stats['slowed_contact_cases']+=contact
# Scheduled monster steps inside a span: exactly 3 of 4, immediate full speed after leaving.
size=json.loads((root/'monster_size.json').read_text());MH=size['height'];ML,MR=size['opaque_bounds'];MX=size['max_x'];MY=size['max_y']
for i,p in enumerate(paths):
    rows={y:[x for x,b in p if b==y] for _,y in p}
    for y,xs in rows.items():
        if len(xs)<5 or y>10:continue
        m=init();setvine(m,i//8,i,len(p))
        m.set('Actor',0);m.set('HP',1);m.set('MonsterX',min(MX,min(xs)*4));m.set('MonsterY',min(MY,y*8))
        for _ in range(4):m.call('MonsterAdvance',x=0,y=0,bank=3)
        assert m.get('MonsterX')==min(MX,min(xs)*4)+3
        # Select a genuinely rank-free swept 12x12 corridor from this exact path.
        clear=next((x,y) for y in range(MY+1) for x in range(MX-3)
                   if not any(rect_hit(q,x+ML,y,MR-ML+5,MH) for q in p))
        m.set('MonsterX',clear[0]);m.set('MonsterY',clear[1])
        for _ in range(4):m.call('MonsterAdvance',x=0,y=0,bank=3)
        assert m.get('MonsterX')==clear[0]+4,(i,clear,m.get('MonsterX'))
        stats['monster_speed_cases']+=1;break
# Actual TIA audio writes: empty swings, border misses, repeated held-FIRE while cooling,
# all HP values including fatal hits, and monster-before-vine with two overlapping monsters.
for ax in range(8):
    for x,y in [(40,40),(0,0),(96,88)]:
        m=init();m.set('GirlX',x);m.set('GirlY',y);m.set('Aim',ax);fire(m);sound(m,False)
        stats['silent_tia_misses']+=1
    for hp in range(1,6):
        m=init();m.set('GirlX',40);m.set('GirlY',40);m.set('Aim',ax)
        for o in (0,1):
            m.set('MonsterX',40+[8,-8,0,0,6,6,-6,-6][ax],o);m.set('MonsterY',40+[2,2,12,-12,10,-10,10,-10][ax],o);m.set('HP',hp,o)
        fire(m);sound(m,True)
        assert m.get('HP')==hp and m.get('HP',1)==hp-1
        m.audio.clear()
        for _ in range(12):fire(m)
        sound(m,False);assert m.get('HP')==hp and m.get('HP',1)==hp-1
        stats['one_target_tia_hits']+=1
for i,p in enumerate(paths):
    o=i//8
    for ax in range(8):
        found=False
        for y in range(8,81,2):
            if found:break
            for x in range(8,89,2):
                rx=x+[8,-8,0,0,6,6,-6,-6][ax];ry=y+[2,2,12,-8,10,-6,10,-6][ax]
                if not any(rect_hit(q,rx,ry,8,8) for q in p):continue
                m=init();setvine(m,o,i,len(p));m.set('GirlX',x);m.set('GirlY',y);m.set('Aim',ax)
                fire(m);sound(m,True);assert m.get('SkipGrow')
                commit_hit(m);assert m.get('VineDamage',o)==1
                stats['rank_tia_hits']+=1
                m=init();setvine(m,o,i,len(p));m.set('GirlX',x);m.set('GirlY',y);m.set('Aim',ax)
                m.set('HP',2);m.set('MonsterX',min(MX,rx));m.set('MonsterY',min(MY,ry))
                fire(m);sound(m,True);assert m.get('HP')==1 and not m.get('SkipGrow') and not m.get('VineDamage',o)
                stats['priority_tia_hits']+=1;found=True;break
# Door wait ranges and closing effect, both slots, separate active timers.
for expert,sw in [(0,191),(1,255)]:
    for opened in (0,1):
        for seed in range(1,256):
            m=init();m.m[0x282]=sw;m.set('Rand',seed);m.set('DoorOpen',opened)
            m.call('SetDoorWait',x=0,bank=3)
            lo,hi={(0,0):(14,29),(0,1):(6,13),(1,0):(12,27),(1,1):(4,11)}[expert,opened]
            assert lo<=m.get('DoorTimer')<=hi
            stats['difficulty_door_wait_cases']+=1
for o in (0,1):
    for hp in (0,1):
        m=init();m.set('GirlX',96*o);m.set('GirlY',44)
        m.set('DoorOpen',1,o);m.set('DoorTimer',10,o);m.set('DoorTimer',9,o^1);m.set('HP',hp,o)
        m.call('DoorTouch',bank=3)
        assert not m.get('DoorOpen',o) and m.get('DoorTimer',o)==(10 if hp else 20) and m.get('DoorTimer',o^1)==9
        m.call('DoorTouch',bank=3);assert m.get('DoorTimer',o)==(10 if hp else 20)
        stats['door_close_independent_cases']+=1
    m=init();m.set('HP',1,o);m.set('MonsterX',48,o);m.set('MonsterY',44,o);m.set('Swing',6)
    m.call('Contact',bank=3);assert m.get('Dead') and not m.get('Swing')
    m.set('MinBin',3);m.set('SecBin',17);m.m[12]=0
    for _ in range(100):
        m.phase('Game',3,'WaitOver',3);assert m.get('Dead') and (m.get('MinBin'),m.get('SecBin'))==(3,17)
    m.m[0x282]=254;m.phase('Game',3,'WaitOver',3);assert not m.get('Dead') and (m.get('MinBin'),m.get('SecBin'))==(0,0)
    stats['contact_freeze_reset_cases']+=1
print(json.dumps(dict(stats),indent=2));Path('extended-results.json').write_text(json.dumps(dict(stats),indent=2)+'\n')
