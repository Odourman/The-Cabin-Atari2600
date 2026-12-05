"""Targeted BOG around archived max OS witness; injected fixtures, no natural claim.
Test one-factor perturbations, exact same prestate for every arm."""
from pathlib import Path
import json,sys,hashlib,itertools,collections
p=Path('development/r5/z7_phase.py').resolve();ns={'__file__':str(p)}
exec(p.read_text().split('for mode in (0,64,128,192):')[0],ns)
M,S,frame=ns['Mem'],ns['S'],ns['frame']
assert hashlib.sha256(b''.join(ns['rom'])).hexdigest()=='e2d4a7de308a8dd18d84c30acbe95e93820352a66c2ff5dcfd9351ec1a68a796'
w=json.loads(Path('frozen/focused.json').read_text())['worst']['new_overlap_timing']
base=bytes.fromhex(w['ram']);assert len(base)==128
cases=[('baseline',None,None,w['joy'],w['switch'],w['fire'])]
for k in ('GirlX','GirlY','XFrac','YFrac','Tick','FrameCnt','Cool','Swing','DoorTimer','DoorTimer+1','HP','HP+1','Stun','Stun+1','SpeedAcc','SpeedAcc+1','Timer','Timer+1','MonsterX','MonsterX+1','MonsterY','MonsterY+1','MonsterDrag','MonsterDrag+1'):
 a=S[1][k.split('+')[0]]-128+int('+' in k)
 for delta in (-1,1):
  v=base[a]+delta
  if not 0<=v<=255:continue
  if k.startswith('HP') and v>5:continue
  if k=='GirlX' and v>96 or k=='GirlY' and v>88:continue
  if k.startswith('MonsterX') and v>ns['MX'] or k.startswith('MonsterY') and v>ns['MY']:continue
  cases.append((k+str(delta),a,v,w['joy'],w['switch'],w['fire']))
for j in (15,7,11,13,14,5,6,9,10):
 for f in (0,128):cases.append(('input-'+str(j)+'-'+str(f),None,None,(j<<4)|15,w['switch'],f))
cases.append(('reset',None,None,w['joy'],w['switch']&254,w['fire']))
cases.append(('difficulty',None,None,w['joy'],w['switch']^64,w['fire']))
out=[]
for name,addr,val,joy,sw,fire in cases:
 m=M();m.m[128:256]=base
 if addr is not None:m.m[128+addr]=val
 m.m[0x280]=joy;m.m[0x282]=sw;m.m[12]=fire
 before=bytes(m.m[128:256]).hex()
 try:
  vb,os=frame(m);row=dict(name=name,vb=vb,os=os,stack=256-m.low,after=bytes(m.m[128:256]).hex(),hard_failure=vb>2600 or os>2150)
 except Exception as e:row=dict(name=name,error=repr(e))
 row.update(before=before,input=[joy,sw,fire],changed_address=addr,changed_value=val);out.append(row)
E=Path('evidence');E.mkdir(exist_ok=True);(E/'bog.json').write_text(json.dumps(out,indent=2));print('BOG '+json.dumps([{k:v for k,v in x.items() if k not in ('before','after')} for x in out]))
assert out[0].get('os')==2145,out[0]
assert not any(x.get('hard_failure') or x.get('error') for x in out), 'See preserved counterfactuals'
