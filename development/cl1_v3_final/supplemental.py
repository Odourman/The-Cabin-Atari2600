#!/usr/bin/env python3
"""Replay original four-lookup+vine fixtures, plus HEALTH's explicit
minute/spawn/reset matrix and original protected controller tests.
No runtime edits, tests exact v3b source-built image from proof artifact."""
from pathlib import Path
import sys,json,itertools,collections,random
ROOT=Path(__file__).resolve().parents[2];I,T,E,O=map(lambda x:Path(x).resolve(),sys.argv[1:5]);O.mkdir(exist_ok=True,parents=True)
sys.argv=[str(ROOT/'development/cl1_v3/stress.py'),str(I),str(T),str(E)]
ns={'__file__':str(ROOT/'development/cl1_v3/stress.py')}
exec((ROOT/'development/cl1_v3/stress.py').read_text().split('# exact original witness dictionary:')[0],ns)
envs=ns['envs'];frame=ns['frame'];make=ns['make'];state0=ns['state'];M=envs['B']['Mem'];setvine=envs['B']['setvine'];cat=envs['B']['j'];C=collections.Counter();maxima=collections.Counter();worst={};errors=[]
def check(tag,raw,switch=255,fire=0,joy=255):
 a,m=frame('B',raw,switch,fire,joy,True);b,n=frame('V3',raw,switch,fire,joy,True)
 C[tag+'_cases']+=1
 same=state0(m)==state0(n) and (not n.get('SkipGrow') or n.get('HitOwner')==m.get('HitOwner'))
 if not same:
  C['state_mismatch']+=1
  if len(errors)<10:errors.append([tag,raw.hex(),a,b])
 C['budget_fail']+=b[0]>2600 or b[1]>2150
 maxima[tag+'_vb']=max(maxima[tag+'_vb'],b[0])
 if b[1]>maxima[tag+'_os']:
  maxima[tag+'_os']=b[1];worst[tag]={'before':a,'after':b,'ram':raw.hex(),'switch':switch,'fire':fire,'joy':joy,'trace':n.events}
 return a,b,m,n
for i,j in [(0,8),(2,10),(4,12),(6,14)]:
 t=cat['thresholds'][i*8+j-8];na=max(range(len(t)),key=lambda a:a+t[a]);nb=t[na]
 for aim,dx,dy,p in itertools.product(range(8),(-12,-9,-6,-3,0,2),(-18,-16,-14,-12,-10,-8,-6,-4),range(3)):
  m=M();m.phase('Game',3,'WaitOver',3);setvine(m,0,i,na);setvine(m,1,j,nb)
  for key,val in [('GirlX',48),('GirlY',42),('Tick',p*8-1&255),('Aim',aim),('Facing',0),('PrevFire',0),('Cool',0),('Swing',0),('DoorOpen',1)]:m.set(key,val)
  for slot in (0,1):
   for key,val in [('MonsterX',48+dx),('MonsterY',42+dy),('HP',5),('Speed',0),('SpeedAcc',0),('Stun',0),('ChaseDir',slot),('DoorOpen',1),('DoorTimer',255),('Timer',1)]:m.set(key,val,slot)
  raw=bytes(m.m[128:256]);a,b,old,new=check('original_four',raw)
  for k,o in [('old',old),('new',new)]:
   labels=collections.Counter(e[1] for e in o.events)
   four=labels['CLBRun']==2 and labels['CLARun']==2 and labels['AttackVine']==1
   C[k+'_four_lookup_plus_vine']+=four
   C[k+'_four_plus_vine_hit']+=four and bool(o.get('SkipGrow'))
  assert old.get('Dead')==new.get('Dead')
assert C['old_four_lookup_plus_vine']==C['new_four_lookup_plus_vine']==100 and C['old_four_plus_vine_hit']==C['new_four_plus_vine_hit']==76,C
print('FOUR',dict(C),dict(maxima),flush=True)
# Original HEALTH progression matrix, paired B outcomes and explicit clock/reset checks.
h={};exec((ROOT/'analysis/health-cl1/timing.py').read_text().split("if sys.argv[1]=='make':")[0],h)
seed=bytes.fromhex(h['W']['Bclock'])
for mm,aim in itertools.product([0,1,2,7,11,12,13,15,16,31,63,98,99],range(8)):
 m=make('B',seed,255,0);m.set('RunMode',64);m.set('MinBin',mm);m.set('SecBin',59);m.set('FrameCnt',59);m.set('Tick',(mm*3600+3599)%256);m.set('Aim',aim);m.set('Timer',1,0);m.set('Timer',1,1)
 a,b,old,new=check('minute',bytes(m.m[128:256]))
 assert (new.get('MinBin'),new.get('SecBin'),new.get('FrameCnt'))==((mm+1,0,0) if mm<99 else (99,59,0))
for slot,gy,offset,rng in itertools.product(range(2),[31,32,39,40,41,42,50,56,57],range(4),[1,17,127,255]):
 m=make('B',seed,255,0);m.set('RunMode',64);m.set('GirlX',offset if slot==0 else 96-offset);m.set('GirlY',gy);m.set('Aim',0 if slot==0 else 1);m.set('HP',0,slot);m.set('DoorTimer',1,slot);m.set('DoorOpen',0,slot);m.set('HP',0,1-slot);m.set('DoorTimer',11,1-slot);m.set('DoorOpen',0,1-slot);m.set('Rand',rng);tick=31 if slot==0 else 0;total=46799-((46799-tick)%256);m.set('Tick',tick);m.set('MinBin',total//3600);m.set('SecBin',total//60%60);m.set('FrameCnt',total%60)
 a,b,old,new=check('spawn',bytes(m.m[128:256]))
 if new.get('Dead'):C['spawn_immediate_fatal']+=1;assert new.get('Swing')==0
 if not new.get('DoorOpen',slot):C['spawn_reclosed']+=1
for dead,mode,n in itertools.product([0,1,71,72,255],[0,64],range(8)):
 m=make('B',seed,190|mode,0);m.set('Dead',dead);rec=bytes([n,25,n+1,33]);m.m[0xf0:0xf4]=rec
 a,b,old,new=check('reset',bytes(m.m[128:256]),190|mode)
 assert new.get('Dead')==0 and new.get('InitFlag') and new.get('Tick')==0 and new.get('MinBin')==0 and new.get('FrameCnt')==0 and bytes(new.m[0xf0:0xf4])==rec
# Reuse original targeted protected tests; only explicitly superseded old
# rectangle collision expectations are omitted, replaced by exact paired proof.
s=(ROOT/'development/collision_targeted/targeted.py').read_text()
scope={'ROOT':ROOT,'E':O};exec(s[s.index('def protected_tests('):s.index('allres={}')],scope)
# Original helper writes log files, uses subprocess.
import subprocess
scope['subprocess']=subprocess
protected=dict(scope['protected_tests'](E/'B','Bv3'))
result={'counts':dict(C),'maxima':dict(maxima),'worst':worst,'protected_scripts':protected,'errors':errors}
(O/'supplemental.json').write_text(json.dumps(result,indent=2));print('SUPPLEMENTAL',json.dumps({'counts':dict(C),'maxima':dict(maxima),'protected_scripts':protected,'errors':errors}),flush=True)
assert C['state_mismatch']==C['budget_fail']==0 and not any(protected.values())
