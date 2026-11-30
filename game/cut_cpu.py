"""Actual G3 F6 CPU tests: native bank0 pair-directed cut/append, bank2 G1 clearance,
and native bank2 TryGrow with real F6 bank-switch stubs. Not a TIA simulation."""
from pathlib import Path
import re,random,json,collections
from py65.devices.mpu6502 import MPU
root=Path(__file__).resolve().parent
S=[{m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(root/f'build/bank{i}.sym').read_text(),re.M)} for i in range(4)]
roms=[(root/f'build/bank{i}.bin').read_bytes() for i in range(4)]
T=[46,54,62,70,78,86,94,102,106,114,122,130,138];E=T[1:]+[146]
CELLS=[(10,0),(10,1)]+[(x,y) for y in range(2,11) for x in range(20)]+[(10,11),(10,12)]
IDS={p:i for i,p in enumerate(CELLS)}
D=((1,0),(-1,0),(0,1),(0,-1))
ROOT=((10,0),(10,12))
def loc(p):
    x,y=p
    if y<2:return 0,4<<y
    if y>=11:return 24,4<<(y-11)
    return 3*(y-2)+(0 if x<2 or 10<=x<14 else 1 if x<10 else 2),2>>x if x<2 else 1<<(x-2) if x<10 else 1<<(x-6) if x<14 else 128>>(x-14)
def encode(paths):
    bm=[0]*27;ori=[0]*12;relevant=[0]*12
    occupied={IDS[p]:(i,j) for i,path in enumerate(paths) for j,p in enumerate(path)}
    for cell,(i,j) in occupied.items():
        p=CELLS[cell];b,m=loc(p);bm[b]|=m
        partner=occupied.get(cell^1);pair=cell//2
        value=None
        if partner:
            assert partner[0]==i and abs(partner[1]-j)==1
            value=(partner[1]>j) if cell%2==0 else (partner[1]<j)
        elif 0<j<len(paths[i])-1:
            value=IDS[paths[i][j+1]]>IDS[paths[i][j-1]]
        if value is not None:
            relevant[pair//8]|=1<<(pair%8)
            if value:ori[pair//8]|=1<<(pair%8)
    return bm,ori,relevant,[IDS[p[-1]] if p else 255 for p in paths]
def direction(p,i):
    return D.index((p[-1][0]-p[-2][0],p[-1][1]-p[-2][1])) if len(p)>1 else 2+i
def clearance(paths,p,d):
    x,y=p;l=40+4*x;r=l+4;t=T[y];b=E[y]
    a=(l-(0 if d==0 else 12),t-(0 if d==2 else 16),r+(0 if d==1 else 12),b+(0 if d==3 else 16))
    return not any(a[0]<40+4*q[0]+4 and 40+4*q[0]<a[2] and a[1]<E[q[1]] and T[q[1]]<a[3] for path in paths for q in path)
def legal(paths,i,p,d):
    return p in IDS and (2<=p[1]<=10 or p[1]<2 and i==0 or p[1]>10 and i==1) and clearance(paths,p,d)
class Memory:
    def __init__(self,paths):
        self.m=bytearray(65536);self.bank=0;self.low=256
        bm,ori,mask,tips=encode(paths)
        self.put('VineMap',bm);self.put('Orient',ori);self.put('TipId',tips)
        self.put('VineState',[direction(p,i) for i,p in enumerate(paths)])
        self.put('CutTarget',[255]);self.put('Rand',[87])
        self.m[0x284]=31
    def put(self,n,values):a=S[0][n];self.m[a:a+len(values)]=bytes(values)
    def get(self,n,i=0):return self.m[S[0][n]+i]
    def __getitem__(self,a):
        if 0xfff6<=a<=0xfff9:self.bank=a-0xfff6
        if 0xf000<=a<=0xffff:return roms[self.bank][a-0xf000]
        if 0x180<=a<=0x1ff:a-=0x100
        return self.m[a]
    def __setitem__(self,a,v):
        if 0x180<=a<=0x1ff:
            a-=0x100;self.low=min(self.low,a);assert a>=S[0]['RamEnd'],('stack overlap',hex(a))
        else:assert a<0x80 or 0x80<=a<S[0]['RamEnd'],('write outside RAM',hex(a))
        self.m[a]=v
    def call(self,bank,label,x=0):
        self.bank=bank;a=S[bank][label];self.m[0x200:0x204]=bytes([0x20,a&255,a>>8,0])
        cpu=MPU(memory=self,pc=0x200);cpu.sp=255;cpu.x=x
        while cpu.pc!=0x203:
            cpu.step();assert cpu.processorCycles<30000,(label,hex(cpu.pc))
        assert cpu.sp==255
        return cpu
    def check(self,paths):
        b,o,mask,t=encode(paths)
        assert list(self.m[S[0]['VineMap']:S[0]['VineMap']+27])==b,('bitmap',paths)
        assert list(self.m[S[0]['TipId']:S[0]['TipId']+2])==t,('tips',paths)
        assert all(((a^v)&s)==0 for a,v,s in zip(self.m[S[0]['Orient']:S[0]['Orient']+12],o,mask)),('orientation',paths)
stats=collections.Counter();rng=random.Random(20261130);worst=None;longest=None
def cut(m,paths,i,j):
    global worst
    target=IDS[paths[i][j]];m.put('CutTarget',[target])
    cpu=m.call(0,'CutCore')
    after=[p[:] for p in paths];after[i]=after[i][:j];m.check(after)
    assert m.get('CutTarget')==255 and m.get('VineState',i)&64
    assert m.get('VineState',i)&3==direction(after[i],i)
    assert 120<=m.get('GrowTimer',i)<=151
    stats['cuts']+=1;stats['within_1984']+=cpu.processorCycles<=1984;stats['within_3520']+=cpu.processorCycles<=3520
    if worst is None or cpu.processorCycles>worst['cycles']:worst={'cycles':cpu.processorCycles,'paths':[p[:] for p in paths],'owner':i,'index':j}
    if m.low<256:stats['max_stack']=max(stats['max_stack'],256-m.low)
    return after
def grow(m,paths,i,p,d):
    m.put('CutTarget',[IDS[p]]);m.put('Owner',[i]);m.put('VineState' if i==0 else 'VineState',[d] if i==0 else [m.get('VineState'),d])
    cpu=m.call(0,'GrowCore',i);assert cpu.p&1
    paths[i].append(p);m.check(paths);stats['append']+=1
    stats['max_append_cycles']=max(stats['max_append_cycles'],cpu.processorCycles)
    if m.low<256:stats['max_stack']=max(stats['max_stack'],256-m.low)
for seed in range(160):
    paths=[[],[]];m=Memory(paths);ds=[2,3]
    for tick in range(350):
        i=rng.randrange(2);p=paths[i]
        if p and rng.random()<.015:
            paths=cut(m,paths,i,rng.randrange(len(p)));stats['live_cuts']+=1
        else:
            choices=[ds[i]]*6+list(range(4));rng.shuffle(choices)
            if not p:choices=[2+i]
            for d in choices:
                q=ROOT[i] if not p else (p[-1][0]+D[d][0],p[-1][1]+D[d][1])
                if legal(paths,i,q,d):grow(m,paths,i,q,d);ds[i]=d;break
        if longest is None or sum(map(len,paths))>sum(map(len,longest)):longest=[p[:] for p in paths]
        if tick in (80,160,240,349):
            for i,p in enumerate(paths):
                for j in range(len(p)):cut(Memory(paths),paths,i,j)
            # Actual assembler G1 masks vs exact rectangle oracle, both roots and shared grid.
            for k in range(12):
                q=rng.choice(CELLS);d=rng.randrange(4);probe=Memory(paths)
                probe.put('V0',[q[0]]);probe.put('V1',[q[1]]);probe.put('Temp',[d])
                cpu=probe.call(2,'Clearance')
                assert (cpu.a==0)==clearance(paths,q,d),(paths,q,d)
                stats['clearance']+=1
# Directed actual native growth service, with cross-bank ROM reads. No host candidate injection.
for seed in range(80):
    paths=[[],[]];m=Memory(paths);m.put('Rand',[seed+1])
    for tick in range(120):
        i=tick%2;before=m.get('TipId',i);old=[p[:] for p in paths]
        cpu=m.call(2,'TryGrow',i);after=m.get('TipId',i)
        if before!=after:
            p=CELLS[after];d=m.get('VineState',i)&3
            assert legal(old,i,p,d),(old,i,p,d)
            assert not old[i] or (old[i][-1][0]+D[d][0],old[i][-1][1]+D[d][1])==p
            paths[i].append(p);stats['native_growth']+=1
        else:stats['native_growth_blocked']+=1
        m.check(paths)
        if m.low<256:stats['max_stack']=max(stats['max_stack'],256-m.low)
# Deterministic long G1 witness from 800,000 host-side candidate searches.
witness=[[[10,0],[10,1],[10,2],[10,3],[10,4],[9,4],[8,4],[7,4],[6,4],[5,4],[5,3],[5,2],[4,2],[3,2],[2,2],[1,2],[0,2],[0,3],[0,4],[0,5],[0,6],[0,7],[1,7],[2,7],[3,7],[4,7],[5,7],[6,7],[7,7],[8,7],[9,7],[10,7],[11,7],[12,7],[13,7],[14,7],[14,6],[14,5],[14,4],[14,3],[14,2],[15,2],[16,2],[17,2],[18,2],[19,2],[19,3],[19,4],[19,5],[19,6],[19,7],[19,8],[19,9],[19,10],[18,10],[17,10],[16,10],[15,10],[14,10],[13,10],[12,10],[11,10],[10,10],[9,10],[8,10],[7,10],[6,10],[5,10],[4,10],[3,10],[2,10],[1,10],[0,10]]]
witness=[list(map(tuple,witness[0])),[]]
paths=[[],[]];m=Memory(paths)
for j,p in enumerate(witness[0]):
    d=2 if j==0 else D.index((p[0]-paths[0][-1][0],p[1]-paths[0][-1][1]))
    assert legal(paths,0,p,d),(j,p,d)
    grow(m,paths,0,p,d)
assert paths==witness
for j in range(len(paths[0])):cut(Memory(paths),paths,0,j)
stats['long_witness_cells']=len(paths[0])
stats['long_witness_cuts']=len(paths[0])
if sum(map(len,paths))>sum(map(len,longest)):longest=[p[:] for p in paths]
stats['max_cells']=sum(map(len,longest));stats['max_cycles']=worst['cycles']
result={'stats':dict(stats),'longest':longest,'worst':worst,'scope':'native actual F6 CPU code, no TIA, no maximum-length proof; host exact G1 clearance oracle plus native TryGrow bank switches'}
print(json.dumps(result,indent=2));(root/'build/cut-cpu.json').write_text(json.dumps(result,indent=2)+'\n')
