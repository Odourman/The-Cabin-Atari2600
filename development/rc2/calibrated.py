#!/usr/bin/env python3
"""Replay 32 VERIFICATION calibrated input-bus witnesses on both exact builds.
Input contains ordered VB/OS, prestate, poststate, exact S/J/F pairs."""
from pathlib import Path
import json,sys,struct,gzip,base64,hashlib
R=Path(__file__).resolve().parents[2];E=Path(sys.argv[1]).resolve();s=(R/'development/r5/z7_phase.py').read_text().split('for mode in (0,64,128,192):')[0]
raw=gzip.decompress(base64.b64decode((R/'development/rc1_supplement/cases32.b64').read_text()))
assert hashlib.sha256(raw).hexdigest()=='e1414066dbf073486f53cb7f7c1baf266bf782d9b67eeae528de6666602f4bd2'
def load(path):
 src=s.replace("root=Path(__file__).resolve().parents[2]/'fullgame'","root=Path("+repr(str(path))+")")
 src=src.replace("c=MPU(memory=m,pc=S[0]['Frame']);c.sp=255","c=MPU(memory=m,pc=S[0]['Frame']);c.sp=255;m.cpu=c")
 ns={};exec(src,ns);return ns
out=[];envs={k:load(E/v/'fullgame') for k,v in [('base','base'),('candidate','candidate')]}
offset=0
while offset<len(raw):
 vb,os,n=struct.unpack_from('<HHH',raw,offset);offset+=6
 p=raw[offset:offset+128];r=raw[offset+128:offset+256];pairs=raw[offset+256:offset+256+n];offset+=256+n
 q={'original_vb':vb,'original_os':os,'prestate':p.hex(),'expected_post':r.hex(),'bus':pairs.hex()}
 for label,env in envs.items():
  M,S,frame=env['Mem'],env['S'],env['frame']
  class Fixed(M):
   def __init__(self):super().__init__();self.pos=0;self.timer=None;self.audio=[]
   def __getitem__(self,a):
    tag={0x282:83,0x280:74,12:70}.get(a)
    if tag:
     assert self.pos<len(pairs) and pairs[self.pos]==tag,(hex(a),self.pos,pairs.hex())
     v=pairs[self.pos+1];self.pos+=2
     if tag==70:
      assert bool(r[S[3]['Input']-128]&128)==bool(v)
      return r[S[3]['Input']-128]
     return v
    if a==0x284 and self.timer:
     t,value=self.timer;delta=self.cpu.processorCycles+3-t
     return (value-(delta+63)//64)&255
    return super().__getitem__(a)
   def __setitem__(self,a,v):
    if a==0x296:self.timer=(self.cpu.processorCycles+3,v)
    if a==12:return
    if 0x15<=a<=0x1a:self.audio.append([a,v,self.cpu.processorCycles])
    return super().__setitem__(a,v)
  m=Fixed();m.m[128:256]=p;m.m[12]=r[S[3]['Input']-128]
  v=frame(m);post=bytes(m.m[128:256])
  q[label]={'vb':v[0],'os':v[1],'stack':256-m.low,'bus_consumed':m.pos,'differences':[(hex(i+128),a,b) for i,(a,b) in enumerate(zip(r,post)) if a!=b],'audio':m.audio}
  assert m.pos==len(pairs)
  if label=='base':assert v[1]==os and v[0] in (vb,vb+16) and post==r,(len(out),q[label])
  else:assert v[0]<=2600 and v[1]==os and all(i==0x62 or a==b for i,(a,b) in enumerate(zip(r,post))) and post[0x62]&r[0x62]==post[0x62],(len(out),q[label])
 assert [(a,b) for a,b,c in q['base']['audio']]==[(a,b) for a,b,c in q['candidate']['audio']]
 out.append(q)
assert len(out)==32
res={'cases':out,'summary':{'count':len(out),'protected_ram_equal':32,'os_equal':32,'max_vb':max(q['candidate']['vb'] for q in out),'max_os':max(q['candidate']['os'] for q in out),'max_stack':max(q['candidate']['stack'] for q in out),'cpu_phase_stats':dict(envs['candidate']['stats'])}}
(E/'rc1-calibrated32.json').write_text(json.dumps(res,indent=2));print('CALIBRATED32',json.dumps(res['summary']))
