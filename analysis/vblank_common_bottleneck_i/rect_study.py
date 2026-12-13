import profile as p,json,random,collections
m=p.m;D=p.D
s=m.S[3];R=lambda b,n,i=0:m.ROM[b*4096+(m.S[b][n]&4095)+i]
# Direct execution of frozen routines; no overlay, no changed code.
def call(bank,name,ram,x=0,y=0,a=0):
 c=m.CPU();c.prepare(ram);cycles=c.call(name,x,y,a,bank);return c,cycles
for i in range(256):
 v=R(1,'FullRows',i);assert R(2,'H5FullLo',i)==R(1,'SpanLo',v) and R(2,'H5FullHi',i)==R(1,'SpanHi',v),(i,v)
for i in range(150):assert R(1,'SpanLo',i)==R(2,'H5SpanLo',i) and R(1,'SpanHi',i)==R(2,'H5SpanHi',i)
# Existing exact H5Rect, followed by existing CaptureHitIndex on success.
def compare(r):
 a,t=call(1,'RectService',r);b,u=call(2,'H5Rect',r)
 assert a.c==b.c
 if b.c:
  # JSR ToRect 6 + gate7 + wrapper JSR6 + H5Rect + branch3 + new gate7 + CaptureHitIndex.
  c,v=call(1,'CaptureHitIndex',bytes(b.mem[128:256]),b.x,b.y,b.a);new=29+u+v
  assert a.get('HitOwner')==c.get('HitOwner') and a.get('QY')==c.get('QY') and a.c==c.c
 else:
  c=b;v=0;new=6+7+6+u+2+3+4+6
 # Not full RAM or return-register equivalence; report scratch difference.
 diff=[hex(i) for i in range(128,245) if a.mem[i]!=c.mem[i]]
 return dict(old=13+t,new=new,saving=13+t-new,hit=bool(a.c),h5=u,capture=v,diff=diff)
profiles=json.load(open(D/'results/profiles.json'));out={};
for k,v in profiles.items():
 e=next(e for e in v['entries'] if e['name']=='RectService');out[k]=compare(bytes.fromhex(e['ram']));print(k,out[k])
# Construct cache from exact ROM tables, independent catalogue coordinate oracle.
paths=json.load(open(D/'core/src/combined/catalog.json'))['paths'];states=[]
for i,path in enumerate(paths):
 for L in range(len(path)+1):
  row=path[L-1][1] if L else (12 if i>=8 else 0);base=i*16;ptr=R(1,'PrefixLo',i)+256*R(1,'PrefixHi',i);part=m.ROM[4096+(ptr&4095)+L-1] if L else 0
  states.append((i,L,base,base+row,part))
# Each individual cached row and every horizontal interval against coordinate oracle.
checks=0
for i,L,base,lim,part in states:
 for y in range(13):
  idx=base+y;active=(idx>lim if i>=8 else idx<lim);code=R(1,'FullRows',idx) if active else part if idx==lim else 0
  cells=[x for x,yy in paths[i][:L] if yy==y];expected=set(cells);got=set(range(R(1,'SpanLo',code),R(1,'SpanHi',code)+1)) if code else set();assert got==expected,(i,L,y,got,expected)
  for lo in range(26):
   for hi in range(lo,26):
    a=bool(expected.intersection(range(lo,hi+1)));b=hi>=R(1,'SpanLo',code) and R(1,'SpanHi',code)>=lo;assert a==b;checks+=1
# Bounded deterministic differential sample of actual original opcodes over both owners, axes, widths and edge positions.
rng=random.Random(20261212);raw=bytearray.fromhex(profiles['normal_11']['pre']);low=[x for x in states if x[0]<8];high=[x for x in states if x[0]>=8];hist=collections.Counter();mincase=None;maxcase=None;diffs=collections.Counter()
for n in range(6000):
 r=bytearray(raw)
 for o,x in enumerate((rng.choice(low),rng.choice(high))):
  for name,val in zip(('Length','Base','Limit','Partial'),x[1:]):r[s[name]+o-128]=val
 x=rng.randrange(104);y=rng.randrange(100);w=rng.randrange(min(10,104-x));h=rng.randrange(min(16,100-y));
 for name,val in zip(('RectX','RectY','RectW','RectH'),(x,y,w,h)):r[s[name]-128]=val
 q=compare(bytes(r));hist[(q['hit'],q['saving'])]+=1;diffs.update(q['diff']);q['ram']=r.hex()
 if mincase is None or q['saving']<mincase['saving']:mincase=q
 if maxcase is None or q['saving']>maxcase['saving']:maxcase=q
res=dict(witness=out,rows=len(states)*13,interval_checks=checks,differential_cases=sum(hist.values()),hist=[[*k,v] for k,v in sorted(hist.items())],worst=mincase,best=maxcase,scratch_differences=diffs,placement='conditional bank2 FF65..FF6F wrapper+gate, bank1 FF68..FF6A jump; redirect existing FFB0 gate. No assembled patch.')
(D/'results/rect_study.json').write_text(json.dumps(res,indent=2));print('checks',checks,'worst',mincase,'best',maxcase,'diffs',diffs)
