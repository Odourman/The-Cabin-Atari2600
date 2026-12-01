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
    if expected:assert (m.get('HitOwner'),m.get('HitIndex')) in expected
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
    m.phase('TipPrep',2,'TipPrepEnd',2)
    m.bank=0
    tips=[q[-1] for q in [path(m,0),path(m,1)] if q]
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
        if lines%2 or lines%8==6 or lines==98:
            points=tips if lines%2==0 else p
            assert [x[1] for x in writes]==expect(lines//8,points),(lines,writes,expect(lines//8,points))
            assert colors==[0xc6],(lines,colors)
        else:
            w=doors*16+lines//8
            wl=rom[0][S[0]['WallLeft']-0xf000+w];wr=rom[0][S[0]['WallRight']-0xf000+w]
            mid=rom[0][S[0]['WallRightMid']-0xf000+w]
            assert [x[1] for x in writes]==[240,wl,0,0,mid,wr],(lines,writes)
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
for i,p in enumerate(paths):
    o=i//8
    for n in range(len(p)+1):
        m=Mem();setvine(m,o,i,n);setvine(m,o^1,(o^1)*8,0)
        stats['prefix_states']+=1
        for a,b in p[:n]:
            checkrect(m,a*4,b*8,4,8)
        for _ in range(8):
            checkrect(m,rng.randrange(97),rng.randrange(89),8,12)
        m.set('GirlY',rng.randrange(89));m.set('ObjectY',rng.randrange(89))
        m.set('DoorOpen',rng.randrange(2));m.set('DoorOpen',rng.randrange(2),1)
        raster(m)
for _ in range(128):
    i=rng.randrange(8);k=rng.randrange(8,16);na=rng.randrange(len(paths[i])+1);nb=rng.randrange(j['thresholds'][i*8+k-8][na]+1)
    m=Mem();setvine(m,0,i,na);setvine(m,1,k,nb);m.set('GirlY',rng.randrange(89));m.set('ObjectY',rng.randrange(89));raster(m)
print('catalogue / rectangle / kernel',dict(stats),flush=True)
# Run actual game logic across many ordinary input frames; full TIA is separately Stella.
witnesses=[]
for seed in range(64):
    m=Mem();m.phase('Game',3,'WaitOver',3);m.set('Rand',seed+1)
    old=None;deadframes=0;inp=15
    for f in range(18000):
        p0,p1=path(m,0),path(m,1);pending=m.get('SkipGrow')
        beforecuts=m.get('Cuts')
        select=m.phase('SelectRender',3,'Logic',1)
        cyc=m.phase('Logic',1,'AfterLogic',0)
        stats['max_select_plus_logic']=max(stats['max_select_plus_logic'],select+cyc)
        stats['max_vblank_logic']=max(stats['max_vblank_logic'],cyc)
        for o,p in enumerate((p0,p1)):
            q=path(m,o);assert q[:min(len(p),len(q))]==p[:min(len(p),len(q))]
            if len(q)>len(p):assert len(q)==len(p)+1
            if len(q)<len(p):assert pending
        stats['cut_events']+=(m.get('Cuts')-beforecuts)%256
        assert m.get('Length',1)<=j['thresholds'][(m.get('Base')//16)*8+(m.get('Base',1)//16-8)][m.get('Length')]
        dead=m.get('Dead')
        if dead:deadframes+=1
        else:deadframes=0;stats['active_logic_frames']+=1
        if f%8==0:inp=rng.choice([15,7,11,13,14,5,6,9,10])
        m.m[0x280]=(inp<<4)|15
        m.m[12]=0 if rng.randrange(4) else 128
        m.m[0x282]=254 if deadframes>24 else 255
        g0=(m.get('GirlX'),m.get('GirlY'));capt=m.get('Captured')
        pre=m.m[0x80:0x100].hex(); inputs=[m.m[0x280],m.m[0x282],m.m[12]]
        c=m.phase('Game',3,'WaitOver',3);stats['max_overscan_logic']=max(stats['max_overscan_logic'],c)
        if c+7>2150:
            stats['overscan_over2150']+=1;witnesses.append(dict(seed=seed,frame=f,ram=pre,inputs=inputs,cycles=c))
        if deadframes>24:stats['reset_cases']+=1
        elif dead:
            assert m.get('Dead') and (m.get('GirlX'),m.get('GirlY'))==g0
        elif capt:
            assert (m.get('GirlX'),m.get('GirlY'))==g0
        assert m.get('GirlX')<=96 and m.get('GirlY')<=88
        stats['both_monsters_frames']+=m.get('HP')>0 and m.get('HP',1)>0
        stats['both_vines_frames']+=m.get('Length')>0 and m.get('Length',1)>0
        stats['capture_frames']+=m.get('Captured')!=0
        stats['logic_frames']+=1
Path('worst-witnesses.json').write_text(json.dumps(witnesses,indent=2)+'\n')
print(json.dumps(dict(stats),indent=2));Path('audit-results.json').write_text(json.dumps(dict(stats),indent=2)+'\n')
assert not stats['kernel_over76'],stats
assert not stats['overscan_over2150'],stats
