#!/usr/bin/env python3
from pathlib import Path
import sys,itertools,json
R=Path(__file__).resolve().parents[2];p=R/'development/r5/z7_phase.py';ns={'__file__':str(p)};exec(p.read_text().split('for mode in (0,64,128,192):')[0],ns);M=ns['Mem'];setvine=ns['setvine'];paths=ns['paths'];data=[]
for door,i,j in itertools.product(range(4),range(8),range(8,16)):
 m=M();m.phase('Game',3,'WaitOver',3);setvine(m,0,i,len(paths[i]));setvine(m,1,j,len(paths[j]));a=(i+j+door)%8
 for k,v in [('GirlX',48),('GirlY',42),('Tick',a*8),('Aim',a),('SwingAim',a),('Walk',1),('Facing',8*(a%2)),('Swing',0),('Cool',0),('PrevFire',0),('RunMode',64),('MinBin',99),('SecBin',59),('FrameCnt',59)]:m.set(k,v)
 for o in (0,1):
  for k,v in [('DoorOpen',(door>>o)&1),('DoorTimer',1),('HP',5),('MonsterX',50+8*o),('MonsterY',36+4*o),('Speed',249),('SpeedAcc',255),('Stun',0),('ChaseDir',o),('Timer',1)]:m.set(k,v,o)
 data.append(bytes(m.m[128:245]))
Path(sys.argv[1]).write_bytes(b''.join(data));print('OVERLAP_FIXTURES',len(data))
