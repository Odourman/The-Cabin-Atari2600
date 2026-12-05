"""Bounded final causal control: no ROM edits, no native expansion.
Actual assembled F6 code in py65; hardware timing only from earlier native captures.
Trace read/write direction on TIA $0c separately; preserve both phases and actual PC/register state."""
from pathlib import Path
import json, hashlib, csv, gzip
p=Path('development/r5/z7_phase.py').resolve(); ns={'__file__':str(p)}
exec(p.read_text().split('for mode in (0,64,128,192):')[0],ns)
M,S,frame=ns['Mem'],ns['S'],ns['frame']
assert hashlib.sha256(b''.join(ns['rom'])).hexdigest()=='e2d4a7de308a8dd18d84c30acbe95e93820352a66c2ff5dcfd9351ec1a68a796'
E=Path('evidence'); E.mkdir(exist_ok=True)
w=json.loads(Path('frozen/focused.json').read_text())['worst']['new_overlap_timing'];base=bytes.fromhex(w['ram'])
assert len(base)==128 and base[S[3]['GRFlags']-128]==0
class Bus(M):
 def __init__(self):
  super().__init__();self.fire=128;self.events=[];self.phase_no=0;self.trace=[]
 def __getitem__(self,a):
  v=self.fire if a==12 else super().__getitem__(a)
  if a in (12,0x280,0x282,0x285):self.events.append(('read',a,v))
  return v
 def __setitem__(self,a,v):
  if a in (12,0x296,2):self.events.append(('write',a,v))
  if a!=12:super().__setitem__(a,v)
MPU=ns['MPU']
class Trace(MPU):
 def step(self):
  m=self.memory; b=m.bank;pc=self.pc;opcode=ns['rom'][b][pc-0xf000] if 0xf000<=pc<=0xffff else m.m[pc]
  z=[m.phase_no,b,pc,opcode,self.processorCycles,self.a,self.x,self.y,self.p,self.sp]
  i=len(m.events);ret=super().step();z.extend([self.processorCycles,m.bank,self.pc,self.a,self.x,self.y,self.p,self.sp,json.dumps(m.events[i:])])
  m.trace.append(z);return ret
ns['MPU']=Trace
def run(name,cool,swing,fire):
 m=Bus();m.m[128:256]=base;m.set('Cool',cool);m.set('Swing',swing)
 m.m[0x280]=w['joy'];m.m[0x282]=w['switch'];m.fire=fire
 result=dict(name=name,cool=cool,swing=swing,input=[w['joy'],w['switch'],fire],cadence_relation=swing==0 or cool==swing+8,phases=[])
 for i in range(2):
  m.phase_no=i+1;before=bytes(m.m[128:256]);v,o=frame(m)
  result['phases'].append(dict(vb=v,os=o,before=before.hex(),after=bytes(m.m[128:256]).hex(),stack=256-m.low))
 with gzip.open(E/(name+'.pc.csv.gz'),'wt',newline='') as f:
  cw=csv.writer(f);cw.writerow(['phase','bank','pc','opcode','start_cycles','a','x','y','p','sp','end_cycles','bank_after','pc_after','a_after','x_after','y_after','p_after','sp_after','bus_events']);cw.writerows(m.trace)
 return result
cases=[('archived-reference',0,0,128),('legal-cadence-released',9,1,128),('legal-cadence-pressed',9,1,0),('cool-only-valid',8,0,128)]
out=[]
for args in cases:
 out.append(run(*args));(E/'final-causal-controls.json').write_text(json.dumps(out,indent=2));print('CONTROL',args,[(r['vb'],r['os']) for r in out[-1]['phases']],flush=True)
assert out[0]['phases'][0]['os']==2145
# Do not hide a hard model violation: JSON and trace are retained either way.
assert all(x['cadence_relation'] for x in out)
if any(y['os']>2150 or y['vb']>2600 for x in out for y in x['phases']):
 print('MODEL_BUDGET_EXCEEDED; actual native reachability still unproven')
