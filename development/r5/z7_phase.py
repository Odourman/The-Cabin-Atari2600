"""Actual F6 CPU audit, no TIA timing simulation. Real assembled instructions."""
from pathlib import Path
from py65.devices.mpu6502 import MPU
import re,json,random,collections
root=Path(__file__).resolve().parents[2]/'fullgame'
j=json.loads((root/'catalog.json').read_text());paths=[list(map(tuple,p)) for p in j['paths']]
S=[{m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(root/f'build/bank{i}.sym').read_text(),re.M)} for i in range(4)]
rom=[(root/f'build/bank{i}.bin').read_bytes() for i in range(4)]
size=json.loads((root/'monster_size.json').read_text());H=size['height'];MX=size['max_x'];MY=size['max_y']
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
"""Whole CPU phase execution with explicitly modeled WSYNC and RIOT deadline.
Actual TIA frame results are obtained separately from Stella; no claim that
this is a cycle-exact TIA/RIOT emulator."""
def frame(m):
    m.bank=0;c=MPU(memory=m,pc=S[0]['Frame']);c.sp=255
    timer=None;vb=None;vblines=0;w=0;visible=False;lastws=None;visstart=None
    while not(m.bank==3 and c.pc==S[3]['WaitOver']):
        if (m.bank==0 and c.pc==S[0]['WaitBlank']) or (m.bank==3 and c.pc==S[3]['ResultWaitBlank']):
            assert timer is not None
            vb=c.processorCycles-timer+4
            stats['max_vblank_timer_to_first_read']=max(stats['max_vblank_timer_to_first_read'],vb)
            if vb>2600:stats['vblank_over2600']+=1
            # Explicitly model waiting for TIM64T underflow; no RAM/game mutation.
            c.processorCycles=max(c.processorCycles,timer+43*64)
            m.m[0x285]=128
        pc=c.pc;op=m[pc];addr=(m[pc+1] if op==0x85 else m[pc+1]+256*m[pc+2] if op==0x8d else None)
        c.step()
        if addr==1:
            if c.a==0:visible=True;visstart=c.processorCycles
            elif visible:
                visible=False
                assert (c.processorCycles-visstart)//76==192,(c.processorCycles-visstart,hex(pc))
        if addr==2:
            if visible and lastws is not None:
                delta=c.processorCycles-lastws
                stats['whole_visible_max_cycles']=max(stats['whole_visible_max_cycles'],delta)
                assert delta<=76,(hex(pc),m.bank,delta,w)
            c.processorCycles+=(-c.processorCycles)%76;w+=1
            lastws=c.processorCycles
        if addr==0x296:timer=c.processorCycles
        assert c.processorCycles<24000,(hex(pc),m.bank,c.processorCycles)
    ov=c.processorCycles-timer+4
    stats['max_overscan_timer_to_first_read']=max(stats['max_overscan_timer_to_first_read'],ov)
    if ov>2150:stats['overscan_over2150']+=1
    assert c.sp==255
    stats['whole_phase_stack_bytes']=max(stats['whole_phase_stack_bytes'],256-m.low)
    return vb,ov
for mode in (0,64,128,192):
    m=Mem();m.phase('Game',3,'WaitOver',3)
    m.set('RunMode',mode);m.set('Dead',71);m.set('MinBin',99);m.set('SecBin',59)
    for i in range(4):
        frame(m)
        stats['result_transition_frames']+=1
    m.m[0x282]=254;frame(m);frame(m)
    stats['result_reset_cases']+=1
for seed in range(16):
    m=Mem();m.phase('Game',3,'WaitOver',3);m.set('Rand',seed+1)
    deadframes=0
    for i in range(256):
        m.m[0x280]=(rng.choice([15,7,11,13,14,5,6,9,10])<<4)|15
        m.m[12]=0 if rng.randrange(3) else 128
        m.m[0x282]=(254 if deadframes>24 else 255)&(191 if seed%2==0 else 255)
        before=bytes(m.m[128:256]);vb,ov=frame(m)
        if vb>2600 or ov>2150:
            with open('phase-witnesses.jsonl','a') as f:f.write(json.dumps(dict(seed=seed,frame=i,ram=before.hex(),vb=vb,ov=ov))+'\n')
        deadframes=deadframes+1 if m.get('Dead') else 0
        stats['natural_cpu_whole_phase_frames']+=1
# All door combinations and legal Y positions, with both vines active.
for d in range(4):
    for y in range(89):
        m=Mem();m.phase('Game',3,'WaitOver',3)
        setvine(m,0,0,15);setvine(m,1,8,15)
        m.set('DoorOpen',d&1);m.set('DoorOpen',d>>1,1)
        m.set('GirlY',y);m.set('MonsterY',min(MY,88-y));m.set('MonsterX',MX);m.set('HP',1)
        frame(m)
        stats['door_y_whole_frame_cases']+=1
# Long compatible prefix states, maximum HUD digit division, both active monsters,
# attack/cut/grow workloads. Deliberate fixtures, not ordinary game recordings.
for i in range(8):
    for k in range(8,16):
        t=j['thresholds'][i*8+k-8]
        na=max(range(len(t)),key=lambda a:a+t[a]);nb=t[na]
        for mode in range(8):
            m=Mem();m.phase('Game',3,'WaitOver',3)
            setvine(m,0,i,na);setvine(m,1,k,nb)
            m.set('MinBin',99);m.set('SecBin',59);m.set('FrameCnt',59)
            m.set('Rand',rng.randrange(1,256))
            m.set('Timer',1);m.set('Timer',1,1)
            m.set('HP',5);m.set('HP',5,1)
            m.set('Speed',240);m.set('Speed',240,1)
            m.set('SpeedAcc',255);m.set('SpeedAcc',255,1)
            m.set('Swing',6);m.set('Aim',mode);m.set('SwingAim',mode)
            m.set('DoorOpen',1);m.set('DoorOpen',1,1)
            m.set('SndA',8);m.set('SndB',8)
            # Locate valid nonoverlapping actor rectangles in the actual prefix geometry.
            cells=path(m,0)+path(m,1);pos=[]
            for _ in range(1000):
                x=rng.randrange(97);y=rng.randrange(89)
                if any(overlaps((x,y),p0) for p0 in pos):continue
                pos.append((x,y))
                if len(pos)==3:break
            if len(pos)!=3:continue
            for key,idx,xy in [('Girl',0,pos[0]),('Monster',0,pos[1]),('Monster',1,pos[2])]:
                m.set(key+'X',min(MX,xy[0]) if key=='Monster' else xy[0],idx);m.set(key+'Y',min(MY,xy[1]) if key=='Monster' else xy[1],idx)
            if mode%2==0:
                owner=0 if na else 1
                if m.get('Length',owner):
                    m.set('HitOwner',owner);m.set('VineDamage',2 if m.get('Length',owner)<=20 else 3,owner);m.set('SkipGrow',1)
            m.m[0x280]=(rng.choice([7,11,13,14,5,6,9,10])<<4)|15
            m.m[12]=0;m.m[0x282]=191 if mode%2 else 255
            before=bytes(m.m[128:256]);vb,ov=frame(m)
            if vb>2600 or ov>2150:
                with open('phase-witnesses.jsonl','a') as f:f.write(json.dumps(dict(path0=i,path1=k,mode=mode,ram=before.hex(),vb=vb,ov=ov))+'\n')
            stats['late_game_whole_phase_fixtures']+=1
# All legal visible y indices for actor masks, including partially clipped axe.
for i,ys,h in [(0,range(89),12),(1,range(89),12),(2,range(89),12),(3,range(89),12),(4,range(89),12),(5,range(MY+1),H),(6,range(MY+1),H),(7,range(-6,100),8),(8,range(2,91),8),(9,range(12,100),8),(10,range(-7,81),8),(11,[0],0),(12,range(MY+1),H)]:
    a=S[0]['Sprite'+str(i)]-0xf000
    for y in ys:
        for row in range(100):
            off=row-y
            if not 0<=off<h:assert rom[0][a+off]==0,(i,y,row,rom[0][a+off])
            stats['sprite_guard_reads']+=1
# R5 paired rows: each logical feature is sampled for both Y parities.
for i in [5,6,12]:
    a=S[0]['Sprite'+str(i)]-0xf000
    n=H
    sprite=rom[0][a:a+n]
    assert sprite[::2]==sprite[1::2]
    stats['paired_sprite_checks']+=1
print(json.dumps(dict(stats),indent=2));Path('phase-results.json').write_text(json.dumps(dict(stats),indent=2)+'\n')
assert not stats['vblank_over2600'] and not stats['overscan_over2150'],stats
