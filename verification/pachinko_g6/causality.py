"""Recover original two-phase witness, 2x2 counterfactual and bounded neighborhood."""
from pathlib import Path
import json,hashlib,itertools
p=Path('development/r5/z7_phase.py').resolve();ns={'__file__':str(p)}
exec(p.read_text().split('for mode in (0,64,128,192):')[0],ns)
M,S,frame=ns['Mem'],ns['S'],ns['frame']
assert hashlib.sha256(b''.join(ns['rom'])).hexdigest()=='e2d4a7de308a8dd18d84c30acbe95e93820352a66c2ff5dcfd9351ec1a68a796'
class Bus(M):
 def __init__(self):super().__init__();self.fire=128
 def __getitem__(self,a):return self.fire if a==12 else super().__getitem__(a)
 def __setitem__(self,a,v):
  if a!=12:super().__setitem__(a,v)
w=json.loads(Path('frozen/focused.json').read_text())['worst']['new_overlap_timing'];base=bytes.fromhex(w['ram'])
def run(name,cls,raw,joy,sw,fire,n):
 m=cls();m.m[128:256]=raw;m.m[0x280]=joy;m.m[0x282]=sw;m.m[12]=fire
 if isinstance(m,Bus):m.fire=fire
 rows=[]
 for i in range(n):
  before=bytes(m.m[128:256]);v,o=frame(m);rows.append(dict(vb=v,os=o,before=before.hex(),after=bytes(m.m[128:256]).hex(),stack=256-m.low,read12=m[12]))
 return dict(name=name,inputs=[joy,sw,fire],phases=rows)
out=[run(f'{cls.__name__}-{n}',cls,base,w['joy'],w['switch'],w['fire'],n) for cls,n in itertools.product((M,Bus),(1,2))]
E=Path('evidence');E.mkdir(exist_ok=True)
(E/'causality.json').write_text(json.dumps(out,indent=2));print('CAUSALITY',json.dumps(out))
assert out[0]['phases'][0]['os']==1332
good=out[-1];assert max(x['os'] for x in good['phases'])==2145,good
assert max(x['vb'] for x in good['phases'])==2026,good
# Preserve both exact pre-phase states, not full RAM writes in natural capture.
(E/'timing-fixtures.bin').write_bytes(b''.join(bytes.fromhex(x['before'])[:117] for x in good['phases']))
cases=[]
for j,f in itertools.product((15,7,11,13,14,5,6,9,10),(0,128)):
 cases.append((f'input-{j}-{f}',base,(j<<4)|15,w['switch'],f))
for k in ('GirlX','GirlY','XFrac','YFrac','Tick','FrameCnt','Cool','Swing','DoorTimer','HP','Stun','SpeedAcc','Timer','MonsterX','MonsterY','MonsterDrag'):
 for delta in (-1,1):
  a=S[1][k]-128;v=base[a]+delta
  if not 0<=v<=255 or k=='HP' and v>5:continue
  q=bytearray(base);q[a]=v;cases.append((k+str(delta),bytes(q),w['joy'],w['switch'],w['fire']))
res=[]
for args in cases:
 z=run(args[0],Bus,*args[1:],2);res.append(z)
 (E/'corrected-bog.json').write_text(json.dumps(res,indent=2))
 if any(x['os']>2150 or x['vb']>2600 for x in z['phases']):
  print('HARD MODEL WITNESS',json.dumps(z));raise AssertionError('stop affected BOG at first hard model witness; native confirmation required')
print('BOG COMPLETE',len(res),max(x['os'] for z in res for x in z['phases']))
