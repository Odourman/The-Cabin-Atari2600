from pathlib import Path
import cpu_core as c,re,json
D=Path(__file__).resolve().parents[1]
def frozen(n):
 p=D/'runs'/n/'build'
 return ((p/'TheCabin_NTSC_F6.bin').read_bytes(),{i:{k:int(v,16) for k,v in re.findall(r'^(\w+)\s+([0-9a-f]{4})\s',(p/f'bank{i}.sym').read_text(),re.M)} for i in range(4)})
old=frozen('P2MC');new=frozen('rebalance')
def use(pair):c.ROM,c.S=pair
o=c.CPU();n=c.CPU();rows=json.loads((D/'evidence/tables.json').read_text())
use(new)
for i in range(4):
 assert all(old[1][i][k]==new[1][i][k] for k in old[1][i].keys() & new[1][i].keys()),i
def rand(s):return (s>>1)^(180 if s&1 else 0)
counts=dict(respawn=0,closures=0,starts=0,speed=0,antisync=0); stack=255
space=set()
for mode in range(2):
 for seed in range(256):
  for sw in (127,63):
   o.mem[0x282]=n.mem[0x282]=sw
   o.mem[0xf4]=64; n.mem[0xf4]=mode<<6
   o.mem[0x95]=n.mem[0x95]=seed
   o.mem[12]=n.mem[12]=128
   use(old);o.call('InitGame');use(new);n.call('InitGame')
   t=rand(rand(rand((seed^167) or 167))); x=t&1
   assert n.mem[203+x]==4-mode+x and n.mem[204-x]==11-3*mode+(rand(t)&3)
   assert n.mem[149]==o.mem[149]==rand(t)
   for a in range(128,0xf5):
    if a not in (0xf4,203,204):assert n.mem[a]==o.mem[a],(seed,mode,hex(a))
   if not mode:assert n.mem[203:205]==o.mem[203:205]
   counts['starts']+=1
 for x in range(2):
  for v in range(48,192):
   o.mem[:]=bytes(1024);n.mem[:]=bytes(1024)
   o.put('RunMode',64);n.put('RunMode',mode<<6)
   use(old);to=o.call('C1SpeedMode',x=x,a=v)
   use(new);tn=n.call('C1SpeedMode',x=x,a=v)
   assert n.get('Speed',x)==o.get('Speed',x)==v+16 and to==tn and n.writes==o.writes
   counts['speed']+=1
  for minute in [*range(8),14,15,99]:
   idx=min(6,minute)
   for doors in range(4):
    row=(0 if not(doors&(1<<x)) else 2 if doors==3 else 1)
    spec=rows[row*7+idx]['new_Classic' if mode==0 else 'new_Expert']
    mask=int(spec[3][1:],16)>>4
    for seed in range(256):
     n.mem[0xf4]=mode<<6;n.mem[194]=minute;n.mem[205:207]=bytes([doors&1,doors>>1]);n.mem[149]=seed
     o.mem[:]=n.mem; o.mem[0xf4]=64
     w0=n.mem[203+x]
     use(old);t0=o.call('SetDoorWait',x);use(new);t1=n.call('SetDoorWait',x)
     assert t0==t1 and n.mem[149]==o.mem[149]==rand(seed) and n.mem[203+x]==w0
     for pair,m in [(old,o),(new,n)]:
      use(pair);m.pc=pair[1][3]['PAfterSound'];m.cy=0
      while m.pc!=pair[1][3]['Contact']:m.step();assert m.cy<1000
      stack=min(stack,m.low)
     assert n.cy==o.cy and n.mem[203+x]==spec[0]+(rand(seed)&mask)
     if mode==0: assert n.mem[203:205]==o.mem[203:205]
     counts['respawn']+=1
    for other in range(256):
     o.mem[:]=bytes(1024);n.mem[:]=bytes(1024)
     for pair,m in [(old,o),(new,n)]:
      use(pair); y=1-x;m.x=x;m.y=y;m.pc=pair[1][3]['AntiSyncEnter'];m.cy=0;m.mem[203+y]=other;m.mem[205:207]=bytes([doors&1,doors>>1]);m.mem[0xf4]=mode<<6
      while m.pc!=pair[1][3]['SpawnRearm']:m.step();assert m.cy<200
     floor=(1+y if doors==3 else 3+y)
     assert o.cy==n.cy and n.mem[203+y]==o.mem[203+y]==(max(floor,other) if other else 0)
     counts['antisync']+=1
   for hp in [0,1]:
    for v in range(256):
     n.mem[194]=minute;n.mem[0xf4]=mode<<6
     n.mem[140:142]=bytes([96*x,44]);n.mem[197+x]=hp;n.mem[203+x]=v;n.mem[205+x]=1;n.call('DoorTouch')
     assert n.mem[205+x]==0 and n.mem[203+x]==(v if hp else min(255,v+[18,17,16,15,14,12,11][idx]))
     counts['closures']+=1
counts['native_code_spawn_HP_speed_rng']=0
for mode in (0,64):
 for minute in [*range(15),15,99]:
  expected_base=[48,64,80,100,120,140]+[160]*9
  for x in (0,1):
   for r0 in range(256):
    o.mem[:]=bytes(1024);n.mem[:]=bytes(1024)
    for rb,m,rm in ((old,o,64),(new,n,mode)):
     use(rb);m.put('RunMode',rm);m.put('MinBin',minute);m.put('Rand',r0)
     m.call('EnterMonster',x=x)
    r3=rand(rand(rand(r0)))
    assert n.get('Rand')==o.get('Rand')==r3
    assert n.get('Speed',x)==o.get('Speed',x)==expected_base[min(minute,14)]+(r3&31)+16
    assert n.get('HP',x)==o.get('HP',x) and n.cy==o.cy and n.writes==o.writes
    counts['native_code_spawn_HP_speed_rng']+=1
counts['vine_regrow']=0
for hist in range(256):
  compare=[]
  for rom in (old,new):
   use(rom);m=c.CPU();m.bank=1;m.pc=rom[1][1]['RegrowSelect']; m.mem[0xf4]=hist
   while m.pc!=rom[1][1]['RankRegrowStore']:m.step();assert m.cy<100
   compare.append((m.a,m.cy,m.x,m.y))
  assert compare[0][0]==(84 if hist&64 else 56) and compare[1][0]==84
  assert compare[0][1:]==compare[1][1:]
  counts['vine_regrow']+=1
a,b=old[0],new[0]
allowed={0x1000+new[1][1]['RegrowNormal']-0xf000+1}
allowed.update(range(0x3453,0x347c))
for label,size in [('PressureTable',42),('C1SpeedMode',3),('PFirst',2),('PMask',2),('PSecond',2)]:
 st=new[1][3][label];allowed.update(range(0x3000+st-0xf000,0x3000+st-0xf000+size))
diff={i for i,(l,r) in enumerate(zip(a,b)) if l!=r}
assert diff<=allowed and len(a)==len(b)==16384
assert a[0x3d7c:0x3ea5]==b[0x3d7c:0x3ea5]==bytes([0xea])*297
r=dict(counts=counts,min_stack=hex(stack),bank_delta=[sum(i//4096==j for i in diff) for j in range(4)],diff_offsets=[hex(i) for i in sorted(diff)],reserved_bytes=297)
(D/'evidence/model.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
