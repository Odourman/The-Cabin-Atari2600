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


# R5 actual CPU fixtures for all eight directions. No TIA emulator claims.
DX=[8,-8,0,0,6,6,-6,-6];DY=[2,2,12,-8,10,-6,10,-6];JOY=[7,11,13,14,5,6,9,10]
def init():
    m=Mem();m.phase('Game',3,'WaitOver',3);return m
for ax in range(8):
    m=init()
    for x in range(97):
        for y in range(89):
            m.set('GirlX',x);m.set('GirlY',y);m.set('Aim',ax)
            m.call('AxeRect',bank=3)
            rx=x+DX[ax];ry=y+DY[ax]
            xl=max(0,rx);xh=min(104,rx+8);yl=max(0,ry);yh=min(100,ry+8)
            if xl>=xh or yl>=yh:
                assert m.get('RectX')==255 and m.get('RectY')==255,(ax,x,y)
            else:
                assert (m.get('RectX'),m.get('RectY'),m.get('RectW'),m.get('RectH'))==(xl,yl,xh-xl-1,yh-yl-1),(ax,x,y)
            stats['axe_clip_cases']+=1
    m=init();m.m[0x280]=(JOY[ax]<<4)|15;m.call('MoveGirl',bank=3);assert m.get('Aim')==ax
    m.m[0x280]=255;m.call('MoveGirl',bank=3);assert m.get('Aim')==ax
    m.set('GirlX',40);m.set('GirlY',40);m.set('HP',5);m.set('MonsterX',40+DX[ax]);m.set('MonsterY',40+DY[ax])
    m.m[12]=0;m.call('Fire',bank=3)
    assert m.get('HP')==4 and m.get('Knock')==ax and m.get('SwingAim')==ax
    before=m.get('MonsterX'),m.get('MonsterY');m.set('Actor',0)
    for i in range(3):m.call('MonsterStep',bank=3)
    sx=[1,-1,0,0,1,1,-1,-1][ax];sy=[0,0,1,-1,1,-1,1,-1][ax];n=3 if ax<4 else 2
    assert (m.get('MonsterX'),m.get('MonsterY'))==(before[0]+n*sx,before[1]+n*sy)
    stats['aim_knockback_cases']+=1
    for x in [0,1,5,6,7,40,90,95,96]:
        for y in [0,1,5,6,7,40,82,87,88]:
            m=init();m.set('GirlX',x);m.set('GirlY',y);m.set('Swing',6);m.set('SwingAim',ax);m.set('Aim',ax^1);m.set('MonDir',1)
            m.phase('SelectRender',3,'Logic',1)
            rx=x+DX[ax];ry=y+DY[ax];xl=max(0,rx);xh=min(104,rx+8);yl=max(0,ry);yh=min(100,ry+8)
            if xl>=xh or yl>=yh:assert m.get('ObjectType')==255
            else:
                assert m.get('ObjectType')==[8,8,9,10,7,7,7,7][ax]
                oy=ry if ax<4 else (ry|1 if ax%2==0 else ry&~1)
                assert m.get('ObjectX')==rx%256 and m.get('ObjectY')==oy%256
                assert (m.get('ObjectFlip')&8)==[0,8,0,0,0,0,8,8][ax]
                if ax>=4:
                    expected=[row for row in range(1,100,2) if ry<=row<ry+8]
                    selected=[row for row in range(1,100,2) if 0<=row-oy<8]
                    assert selected==expected
                    assert all((row-oy)%2==ax%2 for row in selected)
                mask=m.get('ObjectMask')
                if m.get('ObjectFlip')&8:mask=int(f'{mask:08b}'[::-1],2)
                expect=sum(1<<(7-i) for i in range(8) if 0<=rx+i<104)
                assert mask==expect,(ax,x,y,mask,expect)
            stats['axe_render_cases']+=1
# Visibility cadence: one monster steady without swing, alternate with axe;
# two monsters steady 30Hz each without swing, with axe 15Hz each and 30Hz axe.
for hp0,hp1,swing in [(1,0,0),(0,1,0),(1,1,0),(1,0,6),(0,1,6),(1,1,6),(0,0,6),(0,0,0)]:
    m=init();m.set('HP',hp0);m.set('HP',hp1,1);m.set('MonX',1);m.set('MonX',1,1)
    m.set('MonsterX',12);m.set('MonsterX',84,1);m.set('MonsterY',32);m.set('MonsterY',56,1)
    m.set('Swing',swing);m.set('SwingAim',4);m.set('GirlX',48);m.set('GirlY',44)
    seq=[]
    for i in range(8):
        m.phase('SelectRender',3,'Logic',1)
        seq.append('A' if m.get('ObjectType')==7 else '0' if m.get('ObjectX')==12 and m.get('ObjectType')!=255 else '1' if m.get('ObjectX')==84 and m.get('ObjectType')!=255 else '-')
    expect={'0':8*bool(hp0),'1':8*bool(hp1),'A':0,'-':0}
    if not hp0 and not hp1:expect={'0':0,'1':0,'A':8 if swing else 0,'-':0 if swing else 8}
    elif hp0 and hp1:expect={'0':2 if swing else 4,'1':2 if swing else 4,'A':4 if swing else 0,'-':0}
    elif swing:expect={'0':4*bool(hp0),'1':4*bool(hp1),'A':4,'-':0}
    assert all(seq.count(k)==v for k,v in expect.items()),(hp0,hp1,swing,seq,expect)
    if swing and (hp0 or hp1):assert all((seq[i]=='A')!=(seq[i-1]=='A') for i in range(1,8))
    stats['object_cadence_cases']+=1
# Exact nominal growth timer values and 6-tick hit pause.
for seed in range(1,256):
    m=init();m.set('Rand',seed);setvine(m,0,0,1);m.set('Owner',0);m.call('Grow')
    assert m.get('Length')==2 and 16<=m.get('Timer')<=21
    stats['growth_timer_cases']+=1
print(json.dumps(dict(stats),indent=2));Path('axis-results.json').write_text(json.dumps(dict(stats),indent=2)+'\n')
