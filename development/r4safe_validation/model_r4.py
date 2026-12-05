from pathlib import Path
import sys,json,hashlib,random,collections,itertools
D=Path(__file__).resolve().parent;H=D/'health';sys.path.insert(0,str(H));import model as m
S=m.S;P=S[1];paths=json.loads((D/'base1/fullgame/catalog.json').read_text())['paths']; spans=json.loads((D/'base1/fullgame/catalog.json').read_text())['spans']
roms=[(D/x/'fullgame/build/TheCabin_NTSC_F6.bin').read_bytes() for x in ('base1','candidate')];assert [hashlib.sha256(r).hexdigest() for r in roms]==['e68b9858d9837077f84c4cbcda27980917c4b71530e2b7ee20e7249a46d734f8','3b1e73ce2704b161fb31c471b32afac94b8368fcdf5452a852dbcb320b31a033']
class CPU(m.CPU):
 def __init__(self,rom):self.rom=rom;super().__init__()
 def read(self,a):
  if 0xfff6<=a<=0xfff9:self.bank=a-0xfff6
  if self.bank==1 and 0xf43c<=a<=0xf53b or self.bank==2 and 0xf023<=a<=0xfba2:raise AssertionError(('functional hole',self.bank,a))
  if a>=0xf000:return self.rom[self.bank*4096+a-0xf000]
  return super().read(a)
def c(i):return CPU(roms[i])
def rect(raw,x,y,w,h,reg_y=0,oracle=True):
 a,b=c(0),c(1);a.prepare(raw)
 for k,v in zip(('RectX','RectY','RectW','RectH'),(x,y,w,h)):a.put(k,v)
 raw=bytes(a.mem[128:256]);b.prepare(raw)
 hits=[]
 if oracle:
  for i in [1,0]:
   for xx,yy in paths[a.get('Base',i)//16][:a.get('Length',i)]:
    if x<xx*4+4 and x+w+1>xx*4 and y<yy*8+8 and y+h+1>yy*8:hits.append((yy,1-i,i))
  want=min(hits)[2] if hits else None
 t=a.call('ToRect',y=reg_y);u=b.call('ToRect',y=reg_y)
 if oracle:assert bool(a.c)==(want is not None) and (want is None or a.get('HitOwner')==want),(x,y,w,h,want)
 assert (a.c,a.y,a.bank,a.sp)==(b.c,b.y,b.bank,b.sp) and a.mem[128:245]==b.mem[128:245],(x,y,w,h,a.c,b.c,a.y,b.y)
 return t-u,a.get('HitOwner') if a.c else -1,(a.a,a.x,a.z,a.n,a.v)!=(b.a,b.x,b.z,b.n,b.v)
rng=random.Random(7412026);seeds=[];stats=collections.Counter();savings=[]; owners=collections.Counter()
for j in range(160):
 a=c(0);a.prepare(bytes(128))
 for i,p in enumerate((rng.randrange(8),rng.randrange(8,16))):
  n=rng.choice([0,len(paths[p]),rng.randrange(len(paths[p])+1)]);a.put('Base',p*16,i);a.put('Length',n,i);a.put('Owner',i);a.call('SyncTip',bank=1)
 seeds.append(bytes(a.mem[128:256]))
for seed in seeds:
 for k in range(16):
  x,y=rng.choice([0,1,2,96,103,rng.randrange(104)]),rng.choice([0,1,2,88,99,rng.randrange(100)]);w,h=rng.choice([(7,11),(7,15),(9,11),(7,13),(0,0),(7,7),(2,5)])
  d,owner,regs=rect(seed,x,y,w,h);savings.append(d);owners[owner]+=1;stats['register_diff']+=regs
print('HEALTH 2560',len(savings),min(savings),max(savings),owners,stats,flush=True)
# original guards, varying Y even outside screen
for x,y in itertools.product([0,103,104,255],[0,99,100,255]):rect(seeds[0],x,y,7,11,reg_y=137,oracle=False)
extra=[];exowners=collections.Counter();overlap=0
for p,q in itertools.product(range(8),range(8,16)):
 for kind in range(3):
  a=c(0);a.prepare(bytes(128))
  for k in (p,q):
   i=k//8;a.put('Base',k*16,i);a.put('Length',[0,len(paths[k])//2,len(paths[k])][kind],i);a.put('Owner',i);a.call('SyncTip',bank=1)
  raw=bytes(a.mem[128:256]);common=set(map(tuple,paths[p][:a.get('Length',0)]))&set(map(tuple,paths[q][:a.get('Length',1)]));overlap+=bool(common)
  for x,y in [(0,0),(103,99),(0,99),(103,0),(1,7),(96,88),(48,42)]+[(xx*4,yy*8) for xx,yy in sorted(common)]:
   d,o,_=rect(raw,x,y,0,0,reg_y=29);extra.append(d);exowners[o]+=1
print('additional',len(extra),min(extra),max(extra),exowners,'overlap states',overlap,flush=True)
# Exact HEALTH anchors plus explicit diagnostics. Baseline SAFE may reduce VB, not OS.
J=json.load(open(H/'natural.json'))['verified']; W=json.load(open(H/'pc/final-causal-controls.json'));cases=[dict(w,kind='natural') for w in J]+[dict(kind='diagnostic',file=w['name'],frame=i+1,pre=p['before'],after=p['after'],joy=w['input'][0],switch=w['input'][1],fire=w['input'][2],vb=p['vb'],os=p['os']) for w in W for i,p in enumerate(w['phases'])]
for e in json.load(open(H/'reach_search.json'))['results']:
 if 'full' in e:cases.append(dict(kind='reachable_model',file=e['file'],frame=e['frame'],pre=e['pre'],after=e['after_full'],joy=e['joy'],switch=e['switch'],fire=e['fire'],vb=e['full'][0],os=e['full'][1]))
w=json.load(open(H/'reach_search.json'))['max'];cases.append(dict(w,kind='reachable_native',fire=140))
for z in json.load(open(H/'late_diagnostics.json')):cases.append(dict(kind=z['name'],file='late_diagnostics',frame=0,pre=z['raw'],joy=z['inputs'][0],switch=z['inputs'][1],fire=z['inputs'][2]))
for name in ['soundcheck','soundrank']:
 for z in json.load(open(H/(name+'.json')))['cases']:cases.append(dict(z,kind=name))
results=[]
for z in cases:
 args=bytes.fromhex(z['pre']),z['joy'],z['switch'],z['fire'];a,b=c(0),c(1);t=a.full(*args);u=b.full(*args)
 assert a.mem[128:245]==b.mem[128:245],(z['kind'],z['file'],z['frame'],[(hex(i),a.mem[i],b.mem[i]) for i in range(128,245) if a.mem[i]!=b.mem[i]])
 assert [(x[0],x[1]) for x in a.writes]==[(x[0],x[1]) for x in b.writes]
 aw=[x for x in a.writes if 0x15<=x[0]<=0x1a];bw=[x for x in b.writes if 0x15<=x[0]<=0x1a];assert t[2:4]==u[2:4] and u[4]<=11
 results.append(dict(kind=z['kind'],file=z.get('file'),frame=z.get('frame'),original=t,candidate=u,os_saving=t[1]-u[1],vb_saving=t[0]-u[0],audio_old=aw,audio_new=bw,pre=z['pre'],inputs=args[1:],tags=z.get('tags',[])))
print('full',len(results),'OS min/max',min(r['os_saving'] for r in results),max(r['os_saving'] for r in results),'max candidate',max(r['candidate'][1] for r in results),'shifted audio cases',sum(r['audio_old']!=r['audio_new'] for r in results),flush=True)
for r in results:
 if r['original'][1] in (1912,2023,2153,2051) or r['kind']=='clock_and_high_speed':print(r['kind'],r['file'],r['frame'],r['original'],r['candidate'],flush=True)
(D/'model-result.json').write_text(json.dumps(dict(rect_count=len(savings),rect_savings=[min(savings),max(savings)],rect_owners=owners,rect_slower=sum(x<0 for x in savings),rect_register_diff=stats['register_diff'],extra_count=len(extra),extra_owners=exowners,extra_overlap=overlap,extra_savings=[min(extra),max(extra)],full=results),indent=2))
