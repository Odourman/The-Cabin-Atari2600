#!/usr/bin/env python3
"""Actual RR1 and assembled SAFE ROMs, HEALTH's model and anchors. No FAST."""
from pathlib import Path
import sys,json,hashlib,collections
D=Path(__file__).resolve().parent
H=D/'THE_CABIN_G6_HEALTH_WCET_EVIDENCE';sys.path.insert(0,str(H));import model as m
src=D/'baseline1/fullgame';P=m.S[1]; paths=json.loads((src/'catalog.json').read_text())['paths']; spans=json.loads((src/'catalog.json').read_text())['spans']
roms=[(D/x/'fullgame/build/TheCabin_NTSC_F6.bin').read_bytes() for x in ('baseline1','candidate')]; assert [hashlib.sha256(r).hexdigest() for r in roms]==['55c27a232e360de1e398155a4df8f60d42d7a614ce4be3f6c3dc16935ab3bb3b','e68b9858d9837077f84c4cbcda27980917c4b71530e2b7ee20e7249a46d734f8']
for i in range(16):
 for j in range((i//8)*8,(i//8)*8+8):
  if i!=j:assert paths[i]!=paths[j][:len(paths[i])]
  n=0
  for a,b in zip(paths[i],paths[j]):
   if a!=b:break
   n+=1
  assert roms[0][4096+P['LCP']-0xf000+i*8+j%8]==n
class CPU(m.CPU):
 def __init__(self,rom):self.rom=rom;self.access=[];self.logmem=False;self.dead=set();super().__init__()
 def read(self,a):
  if 0xfff6<=a<=0xfff9:self.bank=a-0xfff6
  if self.bank==1 and 0xf43c<=a<=0xf53b or self.bank==2 and 0xf023<=a<=0xfba2:raise AssertionError(('functional hole',self.bank,a))
  if self.logmem and a in self.dead:raise AssertionError(('live read before overwrite',self.bank,self.pc,a))
  if a>=0xf000:return self.rom[self.bank*4096+a-0xf000]
  return super().read(a)
 def write(self,a,v):
  if self.logmem and a in self.dead:self.access.append(('first_write',self.bank,self.pc,a));self.dead.remove(a)
  super().write(a,v)
 def step(self):
  if self.logmem and self.bank==1 and self.pc==P['GrowBlocked']+3:self.dead={0xa6,0xab,0xbb};self.access.append(('return',self.bank,self.pc))
  super().step()
def lfsr(v):return (v>>1)^(0xb4 if v&1 else 0)
def prefix(c,p,n):
 i=p//8;row=(12 if i else 0) if not n else paths[p][n-1][1];cells=[x for x,y in paths[p][:n] if y==row];assert c.get('Base',i)==p*16 and c.get('Length',i)==n and c.get('Limit',i)==p*16+row and c.get('Partial',i)==(spans.index([min(cells),max(cells)]) if cells else 0)
iso=[];scratch=collections.Counter();maxstack=[0,0];count=0
for p,path in enumerate(paths):
 i=p//8;q=8 if i==0 else 0
 for seed in range(1,256):
  a=CPU(roms[0]);a.prepare(bytes(128))
  for k in (q,p):
   a.put('Owner',k//8);a.put('Base',k*16,k//8);a.put('Length',len(paths[k]),k//8);a.call('SyncTip',bank=1)
  a.put('Owner',i);a.put('Rand',seed);a.put('Timer',37,1-i);a.put('VineDamage',1,1-i)
  raw=bytes(a.mem[128:256]);b=CPU(roms[1]);b.prepare(raw);t=a.call('Grow',bank=1);u=b.call('Grow',bank=1)
  for c in (a,b):
   prefix(c,p,len(path));prefix(c,q,len(paths[q]));assert c.get('Timer',i)==7 and c.get('Timer',1-i)==37 and c.get('Rand')==lfsr(seed) and c.get('VineDamage',1-i)==1 and c.get('Growth')==0
  dif=[k for k in range(128,245) if a.mem[k]!=b.mem[k]];assert set(dif)<={0xa6,0xbb};scratch.update(map(hex,dif));assert a.writes==b.writes and a.bank==b.bank==1
  iso.append(t-u);maxstack=[max(maxstack[j],256-c.low) for j,c in enumerate((a,b))]
  for _ in range(8):
   a.call('Random',bank=1);b.call('Random',bank=1);assert a.a==b.a and a.get('Rand')==b.get('Rand')
  count+=1
print('isolated',count,'savings',min(iso),max(iso),'scratch',scratch,'stack',maxstack,flush=True)
ref=json.loads((D/'THE_CABIN_G6_HEALTH_PROJECT_REVIEW/full_rank.json').read_text());full=[]
for w in ref['full_cases']:
 args=(bytes.fromhex(w['pre']),w['joy'],w['switch'],w['fire']);a,b=[CPU(r) for r in roms];a.trace_enabled=b.trace_enabled=True;a.logmem=b.logmem=True
 t=a.full(*args);u=b.full(*args)
 assert list(t)==w['baseline'] and bytes(a.mem[128:256]).hex()==w['after'],(w['file'],w['frame'],t,w['baseline'])
 assert a.mem[128:245]==b.mem[128:245],(w['file'],w['frame'])
 assert [(x[0],x[1]) for x in a.writes]==[(x[0],x[1]) for x in b.writes]
 assert [x for x in a.writes if 0x15<=x[0]<=0x1a]==[x for x in b.writes if 0x15<=x[0]<=0x1a]
 assert t[1:4]==u[1:4] and u[4]<=11 and u[0]<=2600 and u[1]<=2150 and not a.dead and not b.dead
 changed=[(r,s) for r,s in zip(a.writes,b.writes) if r[2]!=s[2]]
 full.append({'file':w['file'],'frame':w['frame'],'original':t,'safe':u,'saving':t[0]-u[0],'different_tia_write_times':len(changed),'first_changed_writes':changed[:12],'scratch_access_original':a.access,'scratch_access_safe':b.access})
print('full',len(full),'savings',min(x['saving'] for x in full),max(x['saving'] for x in full),'peak',full[0]['original'],full[0]['safe'],flush=True)
result={'isolated':count,'rng_continuation_draws':count*8,'isolated_saving':[min(iso),max(iso)],'isolated_stack':maxstack,'scratch_diff':dict(scratch),'full_pairs':len(full),'full_cases':full,'full_saving':[min(x['saving'] for x in full),max(x['saving'] for x in full)],'max_vb':[max(x[k][0] for x in full) for k in ('original','safe')],'max_os':[max(x[k][1] for x in full) for k in ('original','safe')],'max_stack':[max(x[k][4] for x in full) for k in ('original','safe')]}
(D/'model-result.json').write_text(json.dumps(result,indent=2))
