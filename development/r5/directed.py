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

# All length classes, persistent damage, reset and hit-only sound.
def init():
    m=Mem();m.phase('Game',3,'WaitOver',3);return m
def fire(m):
    m.m[12]=0;m.call('Fire',bank=3)
def release(m):
    m.m[12]=128;m.call('Fire',bank=3)
def transaction(m):
    m.phase('Logic',1,'AfterLogic',0)
for i,p in enumerate(paths):
    o=i//8
    for n in range(1,len(p)+1):
        m=init();setvine(m,o,i,n);setvine(m,o^1,(o^1)*8,0)
        hp=2 if n<=8 else 3 if n<=20 else 4
        m.set('Timer',o+11,o)
        for k in range(hp):
            m.set('HitOwner',o);m.set('SkipGrow',1);transaction(m)
            assert m.get('VineHits')==k+1
            if k+1<hp:
                assert path(m,o)==p[:n] and m.get('VineDamage',o)==k+1
                assert m.get('Timer',o)>=6
            else:
                assert not path(m,o) and not m.get('VineDamage',o) and m.get('Timer',o)==36
                assert m.get('Partial',o)==0
                assert m.get('Limit',o)==m.get('Base',o)+(12 if o else 0)
                c=m.call('ToRect',bank=3) # no occupied rows when both empty
                assert not c.p&1
            assert not path(m,o^1)
            stats['damage_transactions']+=1
        stats['destruction_cases']+=1
    for ax in range(8):
        found=False
        for gy in range(8,81,2):
            if found:break
            for gx in range(8,89,2):
                rx=gx+[8,-8,0,0,6,6,-6,-6][ax];ry=gy+[2,2,12,-8,10,-6,10,-6][ax]
                if not any(rect_hit(q,rx,ry,8,8) for q in p):continue
                m=init();setvine(m,o,i,len(p));setvine(m,o^1,(o^1)*8,0)
                m.set('GirlX',gx);m.set('GirlY',gy);m.set('Aim',ax);fire(m)
                assert m.get('SkipGrow') and m.get('HitOwner')==o and m.get('SndA')==4
                transaction(m);assert m.get('VineDamage',o)==1
                stats['axe_rank_hits']+=1;found=True;break
for ax in range(8):
    m=init();m.set('GirlX',40);m.set('GirlY',40);m.set('Aim',ax);fire(m)
    assert not m.get('SndA') and not m.get('SndB') and not m.get('SkipGrow')
    assert m.get('Swing')>0
    stats['silent_misses']+=1
    for hp in range(1,6):
        m=init();m.set('GirlX',40);m.set('GirlY',40);m.set('Aim',ax)
        m.set('MonsterX',40+[8,-8,0,0,6,6,-6,-6][ax]);m.set('MonsterY',40+[2,2,12,-12,10,-10,10,-10][ax]);m.set('HP',hp)
        fire(m);assert m.get('HP')==hp-1 and m.get('MonsterHits')==1 and m.get('SndA')==4
        assert not m.get('SkipGrow')
        stats['monster_hit_cases']+=1
# Exact actual fixed-point speed for unrestricted motion; slowed table tested over 10 frames
# across a full horizontal span of at least five cells. Candidate sweep is conservative by 1px.
for joy,dx,dy in [(7,32,0),(11,-32,0),(13,0,32),(14,0,-32),(5,22,22),(6,22,-23),(9,-23,22),(10,-23,-23)]:
    m=init()
    for _ in range(32):
        m.m[0x280]=(joy<<4)|15;m.call('MoveGirl',bank=3)
    assert (m.get('GirlX'),m.get('GirlY'))==(48+dx,44+dy),(joy,dx,dy,m.get('GirlX'),m.get('GirlY'))
    stats['normal_motion_cases']+=1
for i,p in enumerate(paths):
    rows={y:[x for x,b in p if b==y] for _,y in p}
    for y,xs in rows.items():
        if len(xs)<5 or y>10:continue
        m=init();setvine(m,i//8,i,len(p));m.set('GirlX',min(xs)*4);m.set('GirlY',y*8)
        m.m[0x280]=0x7f
        for _ in range(10):m.call('MoveGirl',bank=3)
        assert m.get('GirlX')==min(xs)*4+3,(i,y,m.get('GirlX'))
        stats['slowed_motion_cases']+=1
        break
print(json.dumps(dict(stats),indent=2));Path('directed-results.json').write_text(json.dumps(dict(stats),indent=2)+'\n')
