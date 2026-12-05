from pathlib import Path
import sys,random,itertools,json,collections
D=Path(__file__).parent;src=Path('model_r4.py').read_text();exec(src[:src.index('rng=random.Random')]);rng=random.Random(7412026)
seeds=[];stats=collections.Counter();deltas=collections.defaultdict(list)
for j in range(160):
 a=c(0);a.prepare(bytes(128))
 for i,p in enumerate((rng.randrange(8),rng.randrange(8,16))):
  n=rng.choice([0,len(paths[p]),rng.randrange(len(paths[p])+1)]);a.put('Base',p*16,i);a.put('Length',n,i);a.put('Owner',i);a.call('SyncTip',bank=1)
 seeds.append(bytes(a.mem[128:256]))
# All prefix states: exact actual FullRows only on rows classified full by each owner's limit rule.
cat=json.loads((D/'base1/fullgame/catalog.json').read_text());count=0
for p,path in enumerate(paths):
 for n in range(len(path)+1):
  a=c(0);a.prepare(bytes(128));a.put('Owner',p//8);a.put('Base',p*16,p//8);a.put('Length',n,p//8);a.call('SyncTip',bank=1)
  for y in range(13):
   idx=p*16+y;assert idx==(p*16|y)
   full=idx>a.get('Limit',1) if p//8 else idx<a.get('Limit',0)
   if full:
    val=roms[0][0x1000+P['FullRows']-0xf000+idx];assert val!=0,(p,n,y);count+=1
  stats['prefix_states']+=1
stats['nonzero_full_rows']=count
pos=[(0,0),(1,1),(2,2),(96,88),(95,87),(94,86),(48,42),(0,88),(96,0),(1,87),(95,1)];frac=[0,1,29,30,63,64,127,128,191,192,225,226,254,255]
for j,(idx,p) in enumerate(itertools.product(range(16),pos)):
 for k in range(4):
  raw=seeds[(j*4+k)%len(seeds)] if k else bytes(128)
  a=c(0);a.prepare(raw,idx*16+15,255 if k%2 else 191,128 if k<3 else 0)
  for n,b in [('GirlX',p[0]),('GirlY',p[1]),('XFrac',frac[(j+k)%len(frac)]),('YFrac',frac[(j*3+k)%len(frac)]),('GRFlags',0),('Swing',0 if k!=2 else 1),('HP',1),('MonsterX',min(p[0]+3,88)),('MonsterY',min(p[1]+3,83)),('Tick',j%32)]:a.put(n,b)
  raw=bytes(a.mem[128:256]);b=c(1);b.prepare(raw,a.joy,a.switch,a.fire);t=a.call('MoveGirl');u=b.call('MoveGirl')
  assert a.mem[128:245]==b.mem[128:245] and a.bank==b.bank==3 and a.writes==b.writes
  stats['girl_cases']+=1;stats['girl_mode_'+str(a.switch)]+=1;stats['girl_two_pixel']+=any(abs(a.get(n)-v)==2 for n,v in zip(('GirlX','GirlY'),p));stats['midpoint_hit']+=bool(a.get('GRFlags')&2);deltas['girl'].append(t-u)
# each monster independent, four directions and bounds. Actual MonsterStep, legal speed/acc.
for j,(actor,direction,p,k) in enumerate(itertools.product((0,1),range(4),pos,range(8))):
 a=c(0);a.prepare(seeds[j%len(seeds)],255,191 if k%2==0 else 255,128)
 a.put('Actor',actor);a.put('Tick',7);a.put('GirlX',48);a.put('GirlY',42);a.put('HP',1,actor);a.put('Stun',0,actor);a.put('ChaseDir',direction,actor);a.put('MonsterX',min(p[0],88),actor);a.put('MonsterY',min(p[1],83),actor);a.put('Speed',170 if k%2 else 154,actor);a.put('SpeedAcc',255,actor);a.put('MonsterDrag',k%4,actor)
 raw=bytes(a.mem[128:256]);b=c(1);b.prepare(raw,a.joy,a.switch,a.fire);t=a.call('MonsterStep');u=b.call('MonsterStep')
 assert a.mem[128:245]==b.mem[128:245] and a.bank==b.bank==3 and a.writes==b.writes
 stats['monster_'+str(actor)]+=1;stats['monster_mode_'+str(a.switch)]+=1;stats['monster_drag_hits']+=a.get('MonsterDrag',actor)!=k%4;deltas['monster'].append(t-u)
result=dict(stats=stats,cycle_deltas={k:dict(min=min(v),max=max(v),slower=sum(x<0 for x in v),count=len(v)) for k,v in deltas.items()});print(result);(D/'caller-result.json').write_text(json.dumps(result,indent=2))
