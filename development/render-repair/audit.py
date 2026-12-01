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
    # Execute actual precomputation, no TIA timing simulation; check every merged middle row.
    m.set('PrepWall',(m.get('DoorOpen')+2*m.get('DoorOpen',1))*16+2)
    m.phase('PrepRows',0,'TopBand',2)
    points=path(m,0)+path(m,1)
    def masks(row):
        bits=[0]*40
        for x,y in points:
            if row==y:bits[x+7]=1
        z=[]
        for off in (0,20):
            b=bits[off:off+20];z += [sum(b[i]<<(i+4) for i in range(4)),sum(b[i+4]<<(7-i) for i in range(8)),sum(b[i+12]<<i for i in range(8))]
        return z
    for i in range(9):
        row=i+2;bits=masks(row)
        left=0 if m.get('DoorOpen') else 32
        if row not in (5,6):left=192 if row&1 else 224
        right=(0 if m.get('DoorOpen',1) else 1) if row in (5,6) else (15 if row%2==0 else 7)
        actual=[m.get(k,i) for k in ('Mix0','Mix1','Mix2','Mix3')]
        assert actual==[bits[1]|left,bits[2],bits[3]|right,bits[4]],(row,actual,bits,left,right)
        stats['prepared_rows']+=1
    m.set('RenderMask',255)
    for k,a in [('GirlPtr',S[0]['Sprite0']-m.get('GirlY')),('MonsterPtr',S[0]['Sprite5']-m.get('ObjectY'))]:
        m.set(k,a&255);m.set(k,a>>8,1)
    c=MPU(memory=m,pc=S[0]['RowA']);m.bank=0;c.y=0
    last=None;lines=0;writes=[];colors=[];p0=0
    def check():
        nonlocal lines,p0
        assert p0==1,(lines,p0)
        if lines%2:
            bits=masks(lines//8)
            # All rank data present on mixed lines; no rank cells in either side wall.
            d={a:[v for aa,v,t in writes if aa==a] for a in (13,14,15)}
            assert len(d[13])==2 and len(d[14])==2 and len(d[15])==2,(lines,writes)
            assert d[14][0]&7==bits[1] and d[15][0]==bits[2] and d[13][1]&240==bits[3] and d[14][1]==bits[4],(lines,writes,bits)
            assert colors==[198,36],(lines,colors)
            # TIA PF writes have a separate real-pixel validation.
            for a,v,t in writes:assert t<=66
            stats['mixed_lines']+=1
        lines+=1;p0=0
    while not (m.bank==2 and c.pc==S[2]['BottomWoodFirst']):
        pc=c.pc;op=m[pc];addr=m[pc+1] if op in (0x85,0x86,0x84) else None;val={0x85:c.a,0x86:c.x,0x84:c.y}.get(op,0)
        c.step()
        if addr==2:
            if last is not None:
                delta=c.processorCycles-last
                stats['kernel_max_cycles']=max(stats['kernel_max_cycles'],delta)
                if delta>76:stats['kernel_over76']+=1
                check()
            last=c.processorCycles;writes=[];colors=[]
        elif last is not None:
            if addr in (13,14,15):writes.append((addr,val,c.processorCycles-last))
            if addr==8:colors.append(val)
            if addr==27:p0+=1
        assert c.processorCycles<12000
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
# Random ordinary control stress plus exact damage/destruction invariants.
import os
for seed in range(int(os.getenv('CABIN_SEEDS','16'))):
    m=Mem();m.phase('Game',3,'WaitOver',3);m.set('Rand',seed+1)
    deadframes=0;inp=15
    for f in range(int(os.getenv('CABIN_FRAMES','1800'))):
        p0,p1=path(m,0),path(m,1);pending=m.get('SkipGrow');owner=m.get('HitOwner')
        damage=[m.get('VineDamage',i) for i in (0,1)]
        cyc=m.phase('Logic',1,'AfterLogic',0)
        stats['max_vblank_logic']=max(stats['max_vblank_logic'],cyc)
        for o,p in enumerate((p0,p1)):
            q=path(m,o)
            if len(q)<len(p):
                assert pending and owner==o and not q
                assert not m.get('VineDamage',o) and m.get('Timer',o)==90
                stats['destroyed']+=1
            elif pending and owner==o:
                assert q==p and m.get('VineDamage',o)==damage[o]+1
                stats['nonlethal_hits']+=1
            else:
                assert q[:min(len(p),len(q))]==p[:min(len(p),len(q))]
                assert len(q)<=len(p)+1
                assert m.get('VineDamage',o)==damage[o]
        assert m.get('Length',1)<=j['thresholds'][(m.get('Base')//16)*8+(m.get('Base',1)//16-8)][m.get('Length')]
        dead=m.get('Dead')
        if dead:deadframes+=1
        else:deadframes=0;stats['active_logic_frames']+=1
        if f%8==0:inp=rng.choice([15,7,11,13,14,5,6,9,10])
        m.m[0x280]=(inp<<4)|15
        m.m[12]=0 if rng.randrange(4) else 128
        m.m[0x282]=(254 if deadframes>24 else 255) & (191 if seed%2 else 255)
        before=bytes(m.m[128:256])
        g0=(m.get('GirlX'),m.get('GirlY'))
        c=m.phase('Game',3,'WaitOver',3);stats['max_overscan_logic']=max(stats['max_overscan_logic'],c)
        if c>2150:
            stats['overscan_over2150']+=1
            with open('timing-witnesses.jsonl','a') as out:out.write(json.dumps(dict(seed=seed,frame=f,ram=before.hex(),joy=m.m[0x280],fire=m.m[12],switch=m.m[0x282],cycles=c))+'\n')
        if deadframes>24:stats['reset_cases']+=1
        elif dead:assert m.get('Dead') and (m.get('GirlX'),m.get('GirlY'))==g0
        assert m.get('GirlX')<=96 and m.get('GirlY')<=88
        stats['both_monsters_frames']+=m.get('HP')>0 and m.get('HP',1)>0
        stats['both_vines_frames']+=m.get('Length')>0 and m.get('Length',1)>0
        stats['logic_frames']+=1
print(json.dumps(dict(stats),indent=2));Path('audit-results.json').write_text(json.dumps(dict(stats),indent=2)+'\n')
assert not stats['kernel_over76']
assert not stats['overscan_over2150']
