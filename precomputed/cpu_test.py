"""Exhaustive native per-prefix tests, actual assembled bank1 and actual row stream.
Host oracle compares paths; no claim of independent verification or TIA timing."""
from pathlib import Path
from py65.devices.mpu6502 import MPU
import json,re,random,collections
root=Path(__file__).parent
j=json.loads((root/'catalog.json').read_text());paths=[list(map(tuple,p)) for p in j['paths']];spans=j['spans']
S=[{m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(root/f'build/bank{i}.sym').read_text(),re.M)} for i in range(4)]
rom=[(root/f'build/bank{i}.bin').read_bytes() for i in range(4)]
class Mem:
    def __init__(self):
        self.m=bytearray(65536);self.bank=1;self.low=256
    def __getitem__(self,a):
        if 0xfff6<=a<=0xfff9:self.bank=a-0xfff6
        if 0xf000<=a<=0xffff:return rom[self.bank][a-0xf000]
        if 0x180<=a<=0x1ff:a-=0x100
        return self.m[a]
    def __setitem__(self,a,v):
        if 0x180<=a<=0x1ff:
            a-=0x100;self.low=min(a,self.low);assert a>=S[1]['RamEnd']
        self.m[a]=v
    def set(self,k,v,o=0):self.m[S[1][k]+o]=v
    def get(self,k,o=0):return self.m[S[1][k]+o]
    def call(self,k,x=0,y=0,bank=1):
        self.bank=bank;a=S[bank][k]
        self.m[0x200:0x204]=bytes([0x20,a&255,a>>8,0])
        c=MPU(memory=self,pc=0x200);c.x=x;c.y=y;c.sp=255
        while c.pc!=0x203:
            c.step();assert c.processorCycles<10000,(k,hex(c.pc))
        assert c.sp==255
        return c
def setvine(m,i,p,n):
    m.set('Owner',i);m.set('Base',p*16,i);m.set('Length',n,i)
    m.call('SyncTip')
def state(m,i):return paths[m.get('Base',i)//16][:m.get('Length',i)]
def row(p,y):
    xs=[x for x,r in p if r==y]
    return (min(xs),max(xs)) if xs else (-1,-1)
def rowcheck(m,i):
    p=state(m,i)
    for y in range(13):
        c=m.call('GetRow',i,y)
        assert tuple(spans[c.a])==row(p,y),(p,y,c.a,spans[c.a])
stats=collections.Counter();rng=random.Random(19)
for i,p in enumerate(paths):
    owner=i//8;other=owner^1
    for n in range(len(p)+1):
        m=Mem();setvine(m,other,other*8,0);setvine(m,owner,i,n);rowcheck(m,owner)
        stats['prefixes']+=1
        # all occupied cells and adjacent misses, native hit index
        for k,(x,y) in enumerate(p[:n]):
            m.set('QX',x);m.set('QY',y);c=m.call('HitCell')
            assert c.p&1 and m.get('HitOwner')==owner and m.get('HitIndex')==k,(i,n,k)
            stats['hit_indices']+=1
        for y in range(13):
            for x in (0,13,25):
                m.set('QX',x);m.set('QY',y);c=m.call('HitCell')
                assert bool(c.p&1)==((x,y) in p[:n])
                stats['sample_misses_hits']+=1
        # each length transition after cut; choose every possible random starting state in host, native sample.
        if n:
            for k in sorted({0,n//2,n-1}):
                m=Mem();setvine(m,other,other*8,0);setvine(m,owner,i,n)
                m.set('HitOwner',owner);m.set('HitIndex',k);m.set('Rand',rng.randrange(1,256))
                c=m.call('Cut');assert state(m,owner)==p[:k]
                assert m.get('Safe',owner)==1 and 60<=m.get('Timer',owner)<=75
                rowcheck(m,owner);stats['cut_transactions']+=1
                stats['max_cut_cycles']=max(stats['max_cut_cycles'],c.processorCycles)
                stats['cut_path_switches']+=m.get('Base',owner)//16!=i
                stats['max_stack']=max(stats['max_stack'],256-m.low)
# All possible cut target indices for each complete path.
for i,p in enumerate(paths):
    owner=i//8
    for k in range(len(p)):
        m=Mem();setvine(m,owner,i,len(p));setvine(m,owner^1,(owner^1)*8,0)
        m.set('HitOwner',owner);m.set('HitIndex',k);m.set('Rand',87)
        c=m.call('Cut');assert state(m,owner)==p[:k]
        rowcheck(m,owner);stats['full_path_cut_positions']+=1
        stats['max_cut_cycles']=max(stats['max_cut_cycles'],c.processorCycles)
# Host enumeration of all pair prefixes using incremental conservative separation.
# Native growth tests separately compare actual next step vs current other prefix.
def allowed(q,other):
    return not any(abs(q[0]-x)<=3 and abs(q[1]-y)<=2 for x,y in other)
for a in paths[:8]:
    for b in paths[8:]:
        for na in range(len(a)+1):
            lim=len(b)
            for k,q in enumerate(b):
                if not allowed(q,a[:na]):lim=k;break
            stats['pair_prefixes']+=(len(b)+1)
            stats['legal_pair_prefixes']+=lim+1
for seed in range(48):
    m=Mem();m.set('Rand',seed+1);m.set('MonX',255);m.set('MonY',255);m.set('GirlX',255);m.set('GirlY',255)
    for i in range(2):setvine(m,i,i*8+rng.randrange(8),0)
    for _ in range(180):
        i=rng.randrange(2);old=state(m,i);other=state(m,i^1);m.set('Owner',i)
        if old and rng.random()<.12:
            k=rng.randrange(len(old));m.set('HitOwner',i);m.set('HitIndex',k);c=m.call('Cut')
            assert state(m,i)==old[:k];stats['live_cuts']+=1
        else:
            c=m.call('Grow');new=state(m,i)
            if len(new)>len(old):
                assert new[:-1]==old and allowed(new[-1],other),(old,other,new)
                stats['live_growth']+=1
            else:
                assert new==old
                stats['blocked_growth']+=1
            stats['max_grow_cycles']=max(stats['max_grow_cycles'],c.processorCycles)
            assert m.get('Length',1)<=j['thresholds'][(m.get('Base')//16)*8+(m.get('Base',1)//16-8)][m.get('Length')]
        stats['max_stack']=max(stats['max_stack'],256-m.low)
        assert state(m,i^1)==other
        rowcheck(m,i)
# Exhaustive actual F6 compatibility service, all catalogue prefix pairs.
for i in range(8):
    for k in range(8,16):
        m=Mem();m.set('Base',i*16);m.set('Base',k*16,1)
        for na,lim in enumerate(j['thresholds'][i*8+k-8]):
            m.set('Length',na)
            for nb in range(len(paths[k])+1):
                m.set('Length',nb,1)
                c=m.call('CheckPair')
                assert bool(c.p&1)==(nb<=lim),(i,k,na,nb,lim)
                stats['native_pair_checks']+=1
                stats['native_legal_pairs']+=nb<=lim
                stats['max_pair_cycles']=max(stats['max_pair_cycles'],c.processorCycles)
# Actual kernel bus-write oracle, not a TIA simulation. Compare six PF stores,
# cycle windows, and row stream against paths for all single prefixes plus pairs.
def raster(m):
    for i in range(2):m.set('RowIdx',m.get('Base',i),i)
    m.call('PrepFirst',bank=0)
    m.set('RowCount',0);m.set('MonsterPtr',0);m.set('MonsterPtr',S[0]['MonsterPage']>>8,1)
    p=state(m,0)+state(m,1);c=MPU(memory=m,pc=S[0]['RowA']);c.y=0
    last=None;writes=[];lines=0
    def expect(y):
        bits=[0]*40
        for x,r in p:
            if r==y:bits[x+7]=1
        z=[]
        for off in (0,20):
            b=bits[off:off+20]
            z += [sum(b[i]<<(i+4) for i in range(4)),sum(b[i+4]<<(7-i) for i in range(8)),sum(b[i+12]<<i for i in range(8))]
        return z
    while c.pc!=S[0]['Bottom']:
        pc=c.pc;op=m[pc];addr=m[pc+1] if op==0x85 else None;val=c.a
        c.step()
        if addr==2:
            if last is not None:
                assert c.processorCycles-last<=76,(lines,c.processorCycles-last,hex(pc))
                assert [x[1] for x in writes]==expect(lines//8),(lines,writes,expect(lines//8))
                assert [x[0] for x in writes]==[13,14,15,13,14,15]
                for (_,_,t),(lo,hi) in zip(writes,[(5,21),(5,26),(5,37),(30,48),(41,53),(51,64)]):assert lo<=t<=hi,(lines,t,lo,hi)
                stats['kernel_max_cycles']=max(stats['kernel_max_cycles'],c.processorCycles-last)
                lines+=1
            last=c.processorCycles;writes=[]
        elif addr in (13,14,15) and last is not None:writes.append((addr,val,c.processorCycles-last))
    assert [x[1] for x in writes]==expect(lines//8)
    assert c.processorCycles-last+3<=76
    assert lines==99,lines
    stats['kernel_rows']+=100
for i,p in enumerate(paths):
    for n in range(len(p)+1):
        m=Mem();o=i//8;setvine(m,o,i,n);setvine(m,o^1,(o^1)*8,0);raster(m)
for _ in range(128):
    i=rng.randrange(8);k=rng.randrange(8,16);na=rng.randrange(len(paths[i])+1);nb=rng.randrange(j['thresholds'][i*8+k-8][na]+1)
    m=Mem();setvine(m,0,i,na);setvine(m,1,k,nb);raster(m)
print(json.dumps(dict(stats),indent=2));(root/'build/cpu-results.json').write_text(json.dumps(dict(stats),indent=2)+'\n')
