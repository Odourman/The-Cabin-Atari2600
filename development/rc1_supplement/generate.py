#!/usr/bin/env python3
"""Generate the exact archived 12000 glyph fixture stream and legal
rank-prefix/door/pose/aim/clip matrix from the unmodified rank service."""
from pathlib import Path
import sys,hashlib,itertools,json,collections
R=Path(__file__).resolve().parents[2];E=Path(sys.argv[1]).resolve();E.mkdir(exist_ok=True,parents=True)
seed=bytes.fromhex('70f0000070fc000014180000302c00000000000000df0001000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000101000000000000000000ffff00000000000000000000000000000000000000000000000000000000000000000000000000000040')
# Exact byte offsets and all payloads verified against independent archive SHA.
assert len(seed)==117
glyph=[]
for panel,m,s in itertools.product((1,72),range(100),range(60)):
 b=bytearray(seed)
 for a,v in [(0xc1,panel),(0xc2,m),(0xc3,s),(0xf2,m),(0xf3,s)]:b[a-128]=v
 glyph.append(b)
raw=b''.join(glyph);assert hashlib.sha256(raw).hexdigest()=='eb83e8b540524ef40faec71f5f2f91d3c61a76e9972161bb21873692002d2ca4'
(E/'glyphs.bin').write_bytes(raw)
p=R/'development/r5/z7_phase.py';ns={'__file__':str(p)};exec(p.read_text().split('for mode in (0,64,128,192):')[0],ns);M=ns['Mem'];setvine=ns['setvine'];cat=ns['j'];rows=[];data=[]
for door,i,j,phase in itertools.product(range(4),range(8),range(8,16),range(4)):
 t=cat['thresholds'][i*8+j-8];na=max(range(len(t)),key=lambda a:a+t[a]);nb=t[na]
 m=M();m.phase('Game',3,'WaitOver',3);setvine(m,0,i,na);setvine(m,1,j,nb)
 n=len(rows);aim=(i+j+phase+door)%8
 edge=[(0,0),(96,0),(0,88),(96,88),(48,42),(48,88),(48,0),(96,44)][aim]
 for key,val in [('GirlX',edge[0]),('GirlY',edge[1]),('Tick',phase*8),('Aim',aim),('SwingAim',aim),('Facing',8*((i+phase)&1)),('Walk',phase&1),('Swing',6 if (i+j)&1 else 0),('MonDir',(phase+j)%4),('Cool',0),('PrevFire',0),('RunMode',64),('Dead',0),('FrameCnt',15)]:m.set(key,val)
 for slot in (0,1):
  for key,val in [('DoorOpen',(door>>slot)&1),('DoorTimer',255),('HP',2),('MonX',2),('Speed',0),('SpeedAcc',0),('Stun',0),('ChaseDir',(i+j+slot+phase)%2),('MonsterX',([0,24,48,88][(i+slot+phase)%4])),('MonsterY',([0,24,36,83][(j+slot+phase)%4])),('Timer',255)]:m.set(key,val,slot)
 data.append(bytes(m.m[128:245]));rows.append(dict(frame=11+n,door=door,paths=[i,j],lengths=[na,nb],phase=phase,aim=aim,edge=edge))
(E/'coverage.bin').write_bytes(b''.join(data));(E/'coverage.json').write_text(json.dumps(rows,indent=2))
assert len(rows)==1024 and len(glyph)==12000
print('FIXTURES',len(rows),len(glyph))
