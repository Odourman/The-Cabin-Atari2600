"""Fresh directed full progression and 99:59 records. Not natural gameplay."""
from pathlib import Path
import collections,json
src=Path('verification/cl1_stress/cpu.py').resolve();ns={'__file__':str(src)}
exec(src.read_text().split("profile=os.environ['PROFILE']")[0],ns);M=ns['M']
results={};cases=0
for mode in (191,255):
 for slot in (0,1):
  for minute in (0,1,6,11,12,13,99):
   hp=collections.Counter();speed=collections.Counter()
   for seed in range(1,256):
    m=M();m.m[0x282]=mode;m.phase('Game',3,'WaitOver',3);m.set('MinBin',minute);m.set('Rand',seed);m.call('EnterMonster',x=slot,bank=3)
    h=m.get('HP',slot);s=m.get('Speed',slot);assert 1<=h<=5 and 90+8*min(minute,12)<=s<=153+8*min(minute,12)
    hp[h]+=1;speed[s]+=1;cases+=1
   results[f'{mode}/{slot}/{minute}']={'hp':dict(hp),'speed':dict(speed)}
  assert results[f'{mode}/{slot}/12']==results[f'{mode}/{slot}/13']==results[f'{mode}/{slot}/99']
wait=0
for mode in (191,255):
 for slot in (0,1):
  for opened in (0,1):
   for seed in range(1,256):
    m=M();m.m[0x282]=mode;m.set('DoorOpen',opened,slot);m.set('Rand',seed);m.call('SetDoorWait',x=slot,bank=3)
    lo=(4 if mode==255 else 6) if opened else (12 if mode==255 else 14);assert lo<=m.get('DoorTimer',slot)<=lo+(7 if opened else 15);wait+=1
rec=[]
for mode in (191,255):
 m=M();m.m[0x282]=mode;m.phase('Game',3,'WaitOver',3)
 m.set('MinBin',99);m.set('SecBin',59);m.set('FrameCnt',59);m.call('ClockTick',bank=3)
 assert (m.get('MinBin'),m.get('SecBin'))==(99,59)
 m.set('Dead',71);m.phase('Game',3,'WaitOver',3)
 name='BestExpert' if mode==255 else 'BestNormal';assert (m.get(name+'Min'),m.get(name+'Sec'))==(99,59)
 m.m[0x282]=mode&254;m.phase('Game',3,'WaitOver',3);assert (m.get(name+'Min'),m.get(name+'Sec'))==(99,59)
 rec.append({'mode':mode,'record':[m.get(name+'Min'),m.get(name+'Sec')],'after_reset':[m.get('MinBin'),m.get('SecBin')]})
Path('evidence/progression.json').write_text(json.dumps(dict(spawns=cases,waits=wait,records=rec,groups=results),indent=2));print('CL1_PROGRESSION',cases,wait,rec)
