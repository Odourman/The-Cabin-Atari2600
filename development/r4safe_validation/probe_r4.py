from pathlib import Path
import json,collections
from bus_gate import H,qualify,controls,state,read,sha
D=Path('short');arms=[];out={}
for name in ('original','candidate'):
 d=D/('probe-'+name);rom=(d/'loaded.bin').read_bytes();assert sha(rom)==H[name]
 pcs=(0xf085,0xf0ae) if name=='original' else (0xf07d,0xf09e)
 cases=[];g=None;groups=[];case=None;done=False;holes=[];ctl=None
 def finish():
  global ctl
  assert case is not None and g is None and len(groups)==2
  i,pc,x=case;assert i==len(cases) and pc==pcs[i//150] and x==i%150
  q=qualify(groups,rom);assert q['pc']==pc and q['x']==x and q['pre'][2:7]==(0xa5,x,0x5a,0x75,0xfd)
  if q['hole'] and ctl is None:ctl=controls(groups,rom)
  cases.append(q)
 for l in (d/'probe.log').open():
  s=l.strip().split(',');t=s[0]
  if t=='RR_CASE':
   if case is not None:finish()
   case=int(s[1]),int(s[2],16),int(s[3]);groups=[]
  elif t=='RR_PROBE_DONE':finish();assert s[1]=='300';done=True;break
  elif case is not None:
   if t=='RR_S':assert g is None;g={'pre':state(s),'op':None,'reads':[]}
   elif t=='RR_OP':assert g is not None and g['op'] is None;g['op']=int(s[1],16)
   elif t=='RR_R':assert g is not None;g['reads'].append(read(s))
   elif t=='RR_W':raise AssertionError(l)
   elif t=='RR_E':assert g is not None;g['post']=state(s);groups.append(g);g=None
   elif t=='SAFE_HOLE':holes.append((int(s[1]),int(s[2],16),int(s[3],16),int(s[4]),int(s[5],16),int(s[6]),int(s[7])))
   elif t=='SAFE_FORBIDDEN_READ':raise AssertionError(l)
 assert done and len(cases)==300
 assert holes==[(r[0],r[1],r[2],r[3],q['pc'],q['x'],1) for q in cases for r in q['hole']]
 out[name]=dict(cases=len(cases),cycles=sum(q['cycles']+3 for q in cases),cross=sum(q['cycles']==5 for q in cases),holes=len(holes),controls=ctl)
 arms.append(cases)
# Compare effective data, processor results, relative timing and bus latches, map only instruction fetch address delta.
for a,b in zip(*arms):
 assert a['x']==b['x'] and a['cycles']==b['cycles'] and a['pre'][2:]==b['pre'][2:] and a['post'][2:]==b['post'][2:] and a['cmp_post'][2:]==b['cmp_post'][2:]
 def canon(q):
  pc=q['pc'];start=q['pre'][0];return [(r[0]-start,(r[1]-pc if pc<=r[1]<pc+5 else r[1]),*r[2:]) for r in q['raw']]
 # prior latch of opcode fetch depends only previous probe; identical for same indices.
 assert canon(a)==canon(b),(a['pc'],a['x'],b['pc'])
out['semantic_equivalence']='PASS';out['absolute_physical_no_read']='FAIL';(D/'probe-result.json').write_text(json.dumps(out,indent=2));(D/'probe-validated.json').write_text(json.dumps(arms,indent=2));print(out)
