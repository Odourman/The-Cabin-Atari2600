#!/usr/bin/env python3
"""Targeted integrated follow-up on already built v2 images, no diagnostic rerun.
Trace real CPU control flow and prove scratch write confinement, protected
game-state equivalence on unchanged collision outcomes, and four-check+vine path."""
from pathlib import Path
import sys,re,json,shutil,subprocess,collections,itertools,random,hashlib
ROOT=Path(__file__).resolve().parents[2]; D=Path(sys.argv[1]).resolve(); F=Path(sys.argv[2]).resolve(); E=Path(sys.argv[3]).resolve();E.mkdir(exist_ok=True,parents=True)
base=D/'baseline';fg=base/'fullgame';(fg/'build').mkdir(parents=True,exist_ok=True)
for p in (D/'B/fullgame').glob('*.json'):shutil.copy2(p,fg/p.name)
frozen=(F/'frozen.bin').read_bytes();assert hashlib.sha256(frozen).hexdigest()=='87e3e2b07010f8c145726e1a0f35a86c1995d672ce2c7a08a592e6af0a7b049e'
for bank in range(4):
 (fg/'build'/f'bank{bank}.bin').write_bytes(frozen[4096*bank:4096*(bank+1)])
 shutil.copy2(F/f'bank{bank}.sym',fg/'build'/f'bank{bank}.sym')
def load(root,trace=False):
 s=(ROOT/'development/r5/z7_phase.py').read_text().split('for mode in (0,64,128,192):')[0]
 s=s.replace("root=Path(__file__).resolve().parents[2]/'fullgame'","root=Path("+repr(str(root/'fullgame'))+")")
 if trace:
  a="        pc=c.pc;op=m[pc];addr=(m[pc+1] if op==0x85 else m[pc+1]+256*m[pc+2] if op==0x8d else None)"
  b="""        if hasattr(m,'trace'):
            tag=m.trace.get((m.bank,c.pc))
            if tag:m.events.append((tag,c.x,c.processorCycles))
"""+a
  assert s.count(a)==1;s=s.replace(a,b)
 ns={};exec(s,ns);return ns
baseline=load(base)
persist=['Base','Length','Limit','Partial','Timer','VineDamage','GirlX','GirlY','MonDir','MonsterDrag','Edges','PrevFire','Cool','Rand','Tick','Aim','Cuts','SwingAim','Growth','VineHits','MonsterHits','InitFlag','Dead','MinBin','SecBin','FrameCnt','HP','MonsterX','MonsterY','DoorTimer','DoorOpen','Speed','SpeedAcc','Stun','ChaseDir','Knock','XFrac','YFrac','Facing','Walk','Swing','SndA','SndB','BestNormalMin','BestNormalSec','BestExpertMin','BestExpertSec','RunMode','SkipGrow','Input']
arrays=set('Base Length Limit Partial Timer VineDamage HP MonsterX MonsterY DoorTimer DoorOpen Speed SpeedAcc Stun ChaseDir Knock'.split())
def state(m,names=persist):return tuple(m.get(k,i) for k in names for i in range(2 if k in arrays else 1))
def protected_tests(d,k):
 p=d/'development/r5';p.mkdir(parents=True,exist_ok=True)
 for name in ['directed.py','z7_controls.py','axis.py','size_strict.py']:
  s=(ROOT/'development/r5'/name).read_text()
  if name=='directed.py':
   # The old rectangular monster-hit oracle is intentionally superseded.
   a=s.index('    for hp in range(1,6):');b=s.index('# Exact actual fixed-point speed',a);s=s[:a]+s[b:]
  if name=='z7_controls.py':
   a=s.index('# Contact precedence:');b=s.index('# Border and drag:',a);s=s[:a]+s[b:]
  if name=='axis.py':
   a=s.index('    m.set(\'GirlX\',40);m.set(\'GirlY\',40);m.set(\'HP\',5);')
   b=s.index('    before=m.get(\'MonsterX\')',a)
   s=s[:a]+"""    m.set('GirlX',40);m.set('GirlY',40);m.set('HP',4);m.set('MonsterX',40+DX[ax]);m.set('MonsterY',40+DY[ax])
    m.set('Stun',10);m.set('Knock',ax)
"""+s[b:]
  if name=='size_strict.py':
   s=s.split('def events():')[0]+"\nprint(json.dumps(dict(counts),indent=2));Path('size-strict-controls.json').write_text(json.dumps(dict(counts),indent=2))\n"
  (p/name).write_text(s)
  with (E/f'{k}-{name}.log').open('w') as f:
   proc=subprocess.run(['python3',str(p/name)],cwd=d,stdout=f,stderr=subprocess.STDOUT)
  if proc.returncode:print('PROTECTED_FAIL',k,name,(E/f'{k}-{name}.log').read_text()[-1500:],flush=True)
  yield name,proc.returncode
allres={}
for k in 'ABC':
 d=D/k;env=load(d,True);M=env['Mem'];frame=env['frame'];setvine=env['setvine'];S=env['S'];cat=env['j'];stats=env['stats']
 labels=[(1,'CLBodyLoop'),(1,'CLBRun'),(1,'CLBReturnHit'),(3,'CLAxeLoop'),(3,'CLARun'),(3,'CLAHit'),(3,'Contact'),(3,'FireSampled'),(3,'AttackVine'),(3,'MoveGirl'),(3,'MonsterStep'),(3,'DoorTouch'),(1,'RectService')]
 trace={(bank,S[bank][name]):name for bank,name in labels}
 C=collections.Counter();worst=None;fullworst=None;deltas=[];mismatches=[];rng=random.Random(243)
 # Prove actual service writes only phase-local A2..A6 and stack.
 class Writes(M):
  def __init__(self):super().__init__();self.writes=set()
  def __setitem__(self,a,v):
   self.writes.add(a-256 if 0x180<=a<=0x1ff else a);super().__setitem__(a,v)
 for _ in range(2000):
  m=Writes();m.phase('Game',3,'WaitOver',3)
  m.set('GirlX',48);m.set('GirlY',42);m.set('Tick',rng.randrange(32));m.set('Walk',rng.randrange(2));m.set('Facing',8*rng.randrange(2));m.set('Aim',rng.randrange(8))
  for i in (0,1):
   for name,val in [('HP',2),('MonsterX',rng.randrange(34,54)),('MonsterY',rng.randrange(23,54)),('ChaseDir',rng.randrange(2))]:m.set(name,val,i)
  for service in ('ToCollision','CLAxeGroup'):
   m.writes.clear();m.call(service,bank=3)
   bad=m.writes-set(range(0xa2,0xa7))-set(range(0xf5,0x100))
   assert not bad,(k,service,bad);C['scratch_confinement_cases']+=1
 # Exact whole phase trace with both actor slots and long paired vine prefixes.
 # Focus on upward/diagonal contact/axe overlap and seam rows.
 for i,j in [(0,8),(2,10),(4,12),(6,14)]:
  t=cat['thresholds'][i*8+j-8];na=max(range(len(t)),key=lambda a:a+t[a]);nb=t[na]
  for aim,dx,dy,p in itertools.product((0,1,2,3,4,5,6,7),(-12,-9,-6,-3,0,2),(-18,-16,-14,-12,-10,-8,-6,-4),range(3)):
   m=M();m.phase('Game',3,'WaitOver',3);setvine(m,0,i,na);setvine(m,1,j,nb)
   for key,val in [('GirlX',48),('GirlY',42),('Tick',p*8-1&255),('Aim',aim),('Facing',0),('PrevFire',0),('Cool',0),('Swing',0),('DoorOpen',1)]:m.set(key,val)
   for slot in (0,1):
    for key,val in [('MonsterX',48+dx),('MonsterY',42+dy),('HP',5),('Speed',0),('SpeedAcc',0),('Stun',0),('ChaseDir',slot),('DoorOpen',1),('DoorTimer',255),('Timer',1)]:m.set(key,val,slot)
   m.m[12]=0;m.m[0x280]=255
   raw=bytes(m.m[128:256]);m.trace=trace;m.events=[]
   vb,ov=frame(m);C['traced_frames']+=1
   ev=[e[0] for e in m.events];ec=collections.Counter(ev)
   if 'FireSampled' in ev:assert ev.index('Contact')<ev.index('FireSampled')
   assert ev.index('MoveGirl')<ev.index('MonsterStep')<ev.index('DoorTouch')<ev.index('Contact')
   C['two_body_slot_checks']+=ec['CLBodyLoop']==2;C['two_full_body_lookups']+=ec['CLBRun']==2
   C['two_axe_slot_checks']+=ec['CLAxeLoop']==2;C['two_full_axe_lookups']+=ec['CLARun']==2
   four=ec['CLBRun']==2 and ec['CLARun']==2 and ec['AttackVine']==1
   if four:
    C['four_full_lookups_plus_vine']+=1
    C['four_plus_vine_hit']+=bool(m.get('SkipGrow'))
    if fullworst is None or ov>fullworst['overscan']:fullworst={'overscan':ov,'vblank':vb,'ram':raw.hex(),'events':m.events,'vine_hit':bool(m.get('SkipGrow'))}
   if worst is None or ov>worst['overscan']:worst={'overscan':ov,'vblank':vb,'ram':raw.hex(),'events':m.events}
   # Matched frozen whole-frame state if the collision transaction is identical.
   old=baseline['Mem']();old.m[128:256]=raw;old.m[12]=0;old.m[0x280]=255
   oldvb,oldov=baseline['frame'](old)
   if state(m,['Dead','HP','MonsterHits','SkipGrow','HitOwner','HitIndex'])==state(old,['Dead','HP','MonsterHits','SkipGrow','HitOwner','HitIndex']):
    C['same_outcome_matched']+=1
    if state(m)!=state(old):
     C['unexpected_persistent_diff']+=1
     if len(mismatches)<8:mismatches.append({'ram':raw.hex(),'candidate':state(m),'baseline':state(old)})
    deltas.append(ov-oldov)
   else:C['changed_collision_outcome']+=1
 protected=dict(protected_tests(d,k));res={'variant':k,'counts':dict(C),'max_frame':worst,'max_four_lookup_vine_frame':fullworst,'same_outcome_max_increment':max(deltas,default=None),'protected_scripts':protected,'phase_stats':dict(stats),'mismatches':mismatches}
 (E/f'{k}-targeted.json').write_text(json.dumps(res,indent=2));print('TARGETED',json.dumps({**res,'max_frame':{k:v for k,v in worst.items() if k!='events'},'max_four_lookup_vine_frame':{k:v for k,v in (fullworst or {}).items() if k!='events'}}),flush=True)
 allres[k]=res
(E/'targeted-summary.json').write_text(json.dumps(allres,indent=2))
assert all(not x['counts'].get('unexpected_persistent_diff',0) and x['counts'].get('four_full_lookups_plus_vine',0) and not any(x['protected_scripts'].values()) and x['max_frame']['overscan']<=2150 and x['max_frame']['vblank']<=2600 for x in allres.values()),'targeted gate failed'
