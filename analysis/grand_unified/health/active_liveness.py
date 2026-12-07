import model as m, json, collections, gzip, hashlib, csv
from pathlib import Path
D=Path(__file__).parent; O=D/'results'; R=m.ROM; S=m.S
coolbin=(D/'experiments/cool/bank.bin').read_bytes();cool={(3,i+0xf000):c for i,(a,c) in enumerate(zip(R[12288:],coolbin)) if a!=c}
class C(m.CPU):
 def __init__(self,overlay=None):super().__init__(overlay);self.events=[];self.stage='VB';self.bankchanges=[];self.opcycles=collections.Counter();self.track=False
 def read(self,a):
  z=a-0x100 if 0x180<=a<=0x1ff else a
  if self.track and 128<=z<=255:self.events.append((self.stage,self.cy,self.bank,self.pc,'R',z))
  return super().read(a)
 def write(self,a,v):
  z=a-0x100 if 0x180<=a<=0x1ff else a
  if self.track and 128<=z<=255:self.events.append((self.stage,self.cy,self.bank,self.pc,'W',z))
  super().write(a,v)
  if a==1 and self.phase_name=='full':
   if v==0:self.stage='visible'
   elif self.stage=='visible':self.stage='OS'
 def step(self):
  old=self.bank;pc=self.pc;t=self.cy;st=self.stage;super().step();self.opcycles[(st,old,pc)]+=self.cy-t
  if self.bank!=old:self.bankchanges.append((st,old,self.bank,pc))
 def full(self,*args):self.events=[];self.stage='VB';self.bankchanges=[];self.opcycles=collections.Counter();self.track=True;return super().full(*args)
def readlane(path):
 assert hashlib.sha256((path/'loaded.bin').read_bytes()).digest()==hashlib.sha256(R).digest();rows=[];p=[];joy=[];sw=[];fire=[]
 for l in gzip.open(path/'tia.log.gz','rt'):
  if l.startswith('HEALTH_TIMINT,'):p.append(int(l.split(',')[2]))
  elif l.startswith('H5_RIOT_INPUT,'):
   _,cy,addr,v=l.strip().split(',');(joy if addr=='640' else sw).append(int(v))
  elif l.startswith('H5_READ,'):
   _,cy,addr,v=l.strip().split(',');
   if addr=='12':fire.append(int(v))
  elif l.startswith('CABIN_FRAME,'):
   _,n,sc,r=l.strip().split(',');rows.append(dict(n=int(n),raw=bytes.fromhex(r),p=p,joy=joy,sw=sw,fire=fire));p=[];joy=[];sw=[];fire=[]
 return rows
allrows=[];samples=[];fails=[];adj=[0]*128;stats=collections.defaultdict(collections.Counter);extent={};mix=range(0xa2,0xbd);mix=set(mix)|set(range(0xe5,0xee));hist=collections.Counter();profiles=collections.Counter();swcounts=collections.Counter();cool_examples=[]
for lane in ('cp3-camper','cp3-expert'):
 rows=readlane(D/'cp3full/delivery/native'/lane);cand=[r for r in rows[3:] if len(r['p'])==2 and r['joy'] and r['fire'] and r['sw'] and r['raw'][64] and not r['raw'][65]]
 # stratify natural maximum polls, dual-live, fire, evenly spaced active frames
 sel={r['n'] for r in sorted(cand,key=lambda q:q['p'][1],reverse=True)[:12]+sorted(cand,key=lambda q:q['p'][0],reverse=True)[:8]}
 for f in (lambda r: bool(r['raw'][69] and r['raw'][70]),lambda r: not r['fire'][-1],lambda r: True):
  v=[r for r in cand if f(r)];sel.update(q['n'] for q in v[::max(1,len(v)//16)][:16])
 for n in sorted(sel):
  q=rows[n-1];pre=rows[n-2]['raw'];joy=q['joy'][-1];switch=q['sw'][-1];fire=q['fire'][-1]|12
  c=C();x=c.full(pre,joy,switch,fire)
  if x[:2]!=tuple(q['p']) or bytes(c.mem[128:256])!=q['raw']:
   fails.append(dict(lane=lane,n=n,actual=q['p'],model=x,ramdiff=[f'{i+128:02X}' for i,(a,b) in enumerate(zip(c.mem[128:256],q['raw'])) if a!=b],joy=joy,sw=switch,fire=fire));continue
  # Intra-frame conflict graph: a definition cannot clobber another still live value; no global alias approval.
  live=0
  for st,cy,b,pc,k,a in reversed(c.events):
   idx=a-128;bit=1<<idx
   if k=='W':
    others=live&~bit;adj[idx]|=others
    v=others
    while v:
     w=v&-v;adj[w.bit_length()-1]|=bit;v-=w
    live&=~bit
   else:
    others=live&~bit;adj[idx]|=others
    v=others
    while v:
     w=v&-v;adj[w.bit_length()-1]|=bit;v-=w
    live|=bit
  seen=set()
  for st,cy,b,pc,k,a in c.events:
   stats[a][st+'_'+k]+=1
   if k=='R' and a not in seen:stats[a]['read_before_first_write']+=1
   if k=='W':seen.add(a)
   z=extent.setdefault((a,st),[cy,cy]);z[0]=min(z[0],cy);z[1]=max(z[1],cy)
  profiles.update(c.opcycles);swcounts.update(x[0] for x in c.bankchanges)
  d=C(cool);y=d.full(pre,joy,switch,fire)
  assert bytes(c.mem[128:245])==bytes(d.mem[128:245]),(lane,n,'cool persistent')
  # Compare raw writes by register/value; report timestamp changes, no arbitrary waiver.
  assert [(r,v) for r,v,t in c.writes]==[(r,v) for r,v,t in d.writes],(lane,n,'register values')
  dif=[(r,v,t,u) for (r,v,t),(rr,vv,u) in zip(c.writes,d.writes) if t!=u]
  hist[(x[0]-y[0],x[1]-y[1])]+=1
  if dif or x[:2]!=y[:2]:cool_examples.append(dict(lane=lane,n=n,base=x,patched=y,shift_count=len(dif),shift_registers=dict(collections.Counter(f'{r:02X}' for r,v,t,u in dif)),max_shift=max((abs(t-u) for r,v,t,u in dif),default=0)))
  samples.append(dict(lane=lane,n=n,vb=x[0],os=x[1],stack=x[-1],bank_switches=len(c.bankchanges),both=bool(q['raw'][69] and q['raw'][70]),fire=fire,joy=joy,call_profile=c.calls))
 print(lane,len(sel),'qualified',sum(x['lane']==lane for x in samples),'unmatched',sum(x['lane']==lane for x in fails),flush=True)
# Exact labels by physical byte, within sampled path only. All unobserved values remain allocated.
with (O/'ram_lifetime_observed.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['address','phase_read_write_counts','observed_cycle_extent_by_phase','conflict_degree','conflicting_addresses','new_alias_qualified']);
 for a in range(128,256):w.writerow([f'{a:02X}',json.dumps(stats[a]),json.dumps({st:extent[a,st] for st in ('VB','visible','OS') if (a,st) in extent}),adj[a-128].bit_count(),';'.join(f'{i+128:02X}' for i in range(128) if adj[a-128]>>i&1),'NO'])
with (O/'cpu_profile.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['phase','bank','pc','total_cycles_including_WSYNC_wait']);w.writerows((st,b,f'{pc:04X}',v) for (st,b,pc),v in profiles.most_common())
res=dict(samples=samples,unmatched=fails,qualified=len(samples),dual=sum(x['both'] for x in samples),cool_hist={str(k):v for k,v in hist.items()},cool_examples=cool_examples,conflict_edges=sum(x.bit_count() for x in adj)//2,mix_conflict_edges=sum(bool(adj[a-128]>>(b-128)&1) for a in mix for b in mix if a<b),mix_size=len(mix),observed_ram=sum(bool(v) for v in stats.values()),bank_switch_total=dict(swcounts),limitations='No hardware TIA/RIOT, model exact only at selected matched anchors. Intra-frame conflicts are lower bound; no new aliases authorized. All RAM addresses included, unobserved not free.')
(O/'active_liveness.json').write_text(json.dumps(res,indent=2));print({k:v for k,v in res.items() if k not in ('samples','unmatched','cool_examples')});print('unmatched',fails[:5]);print('cool',cool_examples[:2])
