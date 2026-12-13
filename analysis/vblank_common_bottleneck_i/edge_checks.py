"""Additional bounded checks on original opcodes only; no game-code modification."""
import profile as p,json,random,itertools,collections
m=p.m;D=p.D;s=m.S[3];R=lambda b,n,i=0:m.ROM[b*4096+(m.S[b][n]&4095)+i]
vs=json.load(open(D/'results/profiles.json'));raw=bytearray.fromhex(vs['normal_11']['pre']);r=random.Random(606)
def call(b,n,ram,x=0,y=0,a=0):
 c=m.CPU();c.prepare(bytes(ram));t=c.call(n,x,y,a,b);return c,t
# Signed/clipped raw coordinates, selected boundary cross-product plus deterministic interior.
xy=list(itertools.product([0,1,2,6,7,8,89,90,93,94,95,96],[0,1,2,6,7,8,80,81,82,83,84,86,87,88],range(8)))
xy.extend((r.randrange(97),r.randrange(89),r.randrange(8)) for _ in range(704))
checked=0;valid=0;costs=collections.Counter();signed=lambda v:v-256 if v>=128 else v
for x,y,a in xy:
 ram=bytearray(raw);ram[s['GirlX']-128]=x;ram[s['GirlY']-128]=y
 c,t=call(3,'CLAttackRectX',ram,a,73,0);rx=x+signed(R(3,'AxeDX',a));ry=y+signed(R(3,'AxeDY',a));empty=not(-7<=rx<104 and -7<=ry<100)
 assert c.get('RectX')== (255 if empty else max(0,rx)) and c.get('RectY')==(255 if empty else max(0,ry))
 if not empty:
  assert (c.get('RectW'),c.get('RectH'))==(min(103,rx+7)-max(0,rx),min(99,ry+7)-max(0,ry))
  if c.get('RectW')==c.get('RectH')==7:
   assert (c.get('Tmp'),c.get('Tmp2'))==(c.get('RectX'),c.get('RectY'));assert c.x==a and c.y==73;valid+=1;costs[t+6]+=1
 checked+=1
# Additional R border cases with legal origins but endpoints outside the floor, beyond initial clipped samples.
paths=json.load(open(D/'core/src/combined/catalog.json'))['paths'];states=[]
for i,path in enumerate(paths):
 for L in range(len(path)+1):
  row=path[L-1][1] if L else (12 if i>=8 else 0);ptr=R(1,'PrefixLo',i)+256*R(1,'PrefixHi',i);part=m.ROM[4096+(ptr&4095)+L-1] if L else 0;states.append((i,L,i*16,i*16+row,part))
lo=[a for a in states if a[0]<8];hi=[a for a in states if a[0]>=8];res=[]
for j in range(768):
 z=bytearray(raw)
 for o,a in enumerate((r.choice(lo),r.choice(hi))):
  for n,v in zip(('Length','Base','Limit','Partial'),a[1:]):z[s[n]+o-128]=v
 x=r.choice([0,1,95,96,97,100,103]);y=r.choice([0,1,82,88,92,96,99]);w=r.choice([0,7,9]);h=r.choice([0,7,13,15])
 for n,v in zip(('RectX','RectY','RectW','RectH'),(x,y,w,h)):z[s[n]-128]=v
 a,t=call(1,'RectService',z);b,u=call(2,'H5Rect',z);assert a.c==b.c
 if b.c:
  c,v=call(1,'CaptureHitIndex',b.mem[128:256],b.x,b.y,b.a);new=29+u+v
 else:c=b;new=34+u
 assert bytes(a.mem[128:245])==bytes(c.mem[128:245]);res.append(13+t-new)
# all candidate missed/hit row index OR exact across full legal bases
assert all((b|y)==b+y for b in range(0,256,16) for y in range(13))
print(dict(axe_direct_cases=checked,full_guard_cases=valid,full_call_cycles=dict(costs),rect_border_cases=len(res),rect_border_saving_min=min(res),rect_border_saving_max=max(res)))
(D/'results/edge_checks.json').write_text(json.dumps(dict(axe_direct_cases=checked,full_guard_cases=valid,full_call_cycles=dict(costs),rect_border_cases=len(res),rect_border_saving_min=min(res),rect_border_saving_max=max(res)),indent=2))
