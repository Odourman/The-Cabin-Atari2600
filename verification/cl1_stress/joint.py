"""Fresh diagnostics: full phase, bounded legal coordinates and compatible vine prefixes.
Injected states, not counted as natural gameplay or physical hardware."""
import sys,json,random
from pathlib import Path
src=Path('verification/cl1_stress/cpu.py').resolve()
ns={'__file__':str(src)}
exec(src.read_text().split("profile=os.environ['PROFILE']")[0],ns)
M,S,phase,stats=ns['M'],ns['S'],ns['ns']['frame'],ns['ns']['stats']
j=ns['ns']['j'];setvine=ns['ns']['setvine'];rng=random.Random(6312026)
out=[];bad=[]
for i in range(8):
 for k in range(8,16):
  t=j['thresholds'][i*8+k-8]
  a=max(range(len(t)),key=lambda a:a+t[a]);b=t[a]
  for aim in range(8):
   m=M();m.phase('Game',3,'WaitOver',3)
   setvine(m,0,i,a);setvine(m,1,k,b)
   for key,val in [('MinBin',rng.choice([11,12,13,99])),('SecBin',59),('FrameCnt',59),('Rand',rng.randrange(1,256)),('Timer',1),('HP',5),('Speed',240),('SpeedAcc',255),('DoorOpen',1),('SndA',8),('SndB',8),('Aim',aim),('SwingAim',aim),('GirlX',rng.randrange(16,81)),('GirlY',rng.randrange(25,49))]:m.set(key,val)
   for key,val in [('Timer',1),('HP',5),('Speed',240),('SpeedAcc',255),('DoorOpen',1)]:m.set(key,val,1)
   gx,gy=m.get('GirlX'),m.get('GirlY')
   for idx,dx,dy in [(0,-rng.randrange(6,16),rng.randrange(-17,12)),(1,rng.randrange(3,14),rng.randrange(-17,12))]:
    m.set('MonsterX',max(0,min(88,gx+dx)),idx);m.set('MonsterY',max(0,min(83,gy+dy)),idx)
   m.m[0x280]=(rng.choice([7,11,13,14,5,6,9,10,15])<<4)|15;m.m[12]=0;m.m[0x282]=191 if aim%2 else 255
   raw=bytes(m.m[128:256]).hex();inp=[m.m[0x280],m.m[0x282],m.m[12]]
   try:
    vb,ov=phase(m)
    row=dict(i=i,k=k,aim=aim,ram=raw,inputs=inp,vb=vb,ov=ov,stack=256-m.low,after=bytes(m.m[128:256]).hex())
    if vb>2600 or ov>2150 or row['stack']>11:bad.append(row)
   except AssertionError as e:
    row=dict(i=i,k=k,aim=aim,ram=raw,inputs=inp,error=str(e));bad.append(row)
   out.append(row)
# 99:59 result/reset progression: inject valid max time and clock counter, run real game phase.
for mode in (191,255):
 m=M();m.m[0x282]=mode;m.phase('Game',3,'WaitOver',3)
 m.set('MinBin',99);m.set('SecBin',59);m.set('FrameCnt',59);m.set('HP',0);m.set('HP',0,1)
 m.phase('Game',3,'WaitOver',3)
 print('CL1_CLOCK',mode,m.get('MinBin'),m.get('SecBin'),m.get('FrameCnt'))
 assert (m.get('MinBin'),m.get('SecBin'))==(99,59)
summary=dict(cases=len(out),bad=bad,max_vb=max((r.get('vb',0) for r in out)),max_os=max((r.get('ov',0) for r in out)),max_stack=max((r.get('stack',0) for r in out)),phase_stats=dict(stats),rows=out)
Path('evidence/fresh-joint.json').write_text(json.dumps(summary,indent=2))
print('CL1_JOINT',json.dumps({k:v for k,v in summary.items() if k!='rows'}),flush=True)
assert not bad
